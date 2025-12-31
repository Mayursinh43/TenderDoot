"""Search service for RAG-based tender discovery."""

from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload

from app.models.database import Tender, NICCode, BusinessProfile
from app.services.embedding_service import get_embedding_service
from app.services.llm_service import get_llm_service
from app.core.config import settings
from app.schemas.tender import TenderSearchQuery, TenderWithScore


class SearchService:
    """Service for searching and matching tenders."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.embedding_service = get_embedding_service()

    async def search_tenders(
        self,
        query: TenderSearchQuery,
        business_profile: Optional[BusinessProfile] = None,
    ) -> Tuple[List[TenderWithScore], int, Optional[str]]:
        """Search tenders using RAG approach."""
        results = []
        query_interpretation = None

        # Get search embedding
        search_embedding = None
        if query.query:
            # Try to interpret natural language query with LLM
            try:
                llm = get_llm_service()
                interpreted = llm.interpret_search_query(query.query)
                query_interpretation = f"Searching for: {interpreted.get('search_text', query.query)}"

                # Update query parameters from interpretation
                if interpreted.get("location", {}).get("state") and not query.state:
                    query.state = interpreted["location"]["state"]
                if interpreted.get("value_range", {}).get("min") and not query.min_value:
                    query.min_value = interpreted["value_range"]["min"]
                if interpreted.get("value_range", {}).get("max") and not query.max_value:
                    query.max_value = interpreted["value_range"]["max"]
                if interpreted.get("nic_codes") and not query.nic_codes:
                    query.nic_codes = interpreted["nic_codes"]

                search_text = interpreted.get("search_text", query.query)
            except Exception:
                search_text = query.query

            search_embedding = self.embedding_service.embed_text(search_text)

        # Build base query
        stmt = select(Tender)
        conditions = []

        # Status filter
        if query.status:
            conditions.append(Tender.status == query.status)

        # NIC code filter
        if query.nic_codes:
            conditions.append(Tender.nic_code.in_(query.nic_codes))

        # State filter
        if query.state:
            conditions.append(
                or_(
                    func.lower(Tender.state).contains(query.state.lower()),
                    func.lower(Tender.location).contains(query.state.lower()),
                )
            )

        # Value range filter
        if query.min_value:
            conditions.append(Tender.estimated_value >= query.min_value)
        if query.max_value:
            conditions.append(Tender.estimated_value <= query.max_value)

        # Deadline filter
        if query.deadline_after:
            conditions.append(Tender.submission_deadline >= query.deadline_after)
        if query.deadline_before:
            conditions.append(Tender.submission_deadline <= query.deadline_before)
        else:
            # Default: only show active deadlines
            conditions.append(
                or_(
                    Tender.submission_deadline >= datetime.utcnow(),
                    Tender.submission_deadline.is_(None),
                )
            )

        # Tender type filter
        if query.tender_type:
            conditions.append(func.lower(Tender.tender_type) == query.tender_type.lower())

        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Execute query
        result = await self.db.execute(stmt)
        tenders = result.scalars().all()

        # Calculate match scores
        scored_tenders = []
        for tender in tenders:
            score = await self._calculate_match_score(
                tender, search_embedding, business_profile
            )
            if score >= settings.SIMILARITY_THRESHOLD or not search_embedding:
                scored_tenders.append((tender, score))

        # Sort by score
        scored_tenders.sort(key=lambda x: x[1], reverse=True)

        # Apply pagination
        total = len(scored_tenders)
        start = (query.page - 1) * query.page_size
        end = start + query.page_size
        paginated = scored_tenders[start:end]

        # Convert to response format
        results = []
        for tender, score in paginated:
            tender_dict = {
                "id": tender.id,
                "external_id": tender.external_id,
                "title": tender.title,
                "description": tender.description,
                "organization": tender.organization,
                "department": tender.department,
                "tender_type": tender.tender_type,
                "category": tender.category,
                "nic_code": tender.nic_code,
                "estimated_value": tender.estimated_value,
                "location": tender.location,
                "state": tender.state,
                "publish_date": tender.publish_date,
                "submission_deadline": tender.submission_deadline,
                "opening_date": tender.opening_date,
                "status": tender.status,
                "source": tender.source,
                "source_url": tender.source_url,
                "documents": tender.documents,
                "eligibility_criteria": tender.eligibility_criteria,
                "emd_amount": tender.emd_amount,
                "tender_fee": tender.tender_fee,
                "contact_info": tender.contact_info,
                "keywords": tender.keywords,
                "summary": tender.summary,
                "created_at": tender.created_at,
                "match_score": score,
                "match_reasons": self._get_match_reasons(tender, score, query),
            }
            results.append(TenderWithScore(**tender_dict))

        return results, total, query_interpretation

    async def _calculate_match_score(
        self,
        tender: Tender,
        search_embedding: Optional[List[float]],
        business_profile: Optional[BusinessProfile],
    ) -> float:
        """Calculate match score for a tender."""
        scores = []
        weights = []

        # Semantic similarity with search query
        if search_embedding and tender.embedding:
            semantic_score = self.embedding_service.compute_similarity(
                search_embedding, list(tender.embedding)
            )
            scores.append(semantic_score)
            weights.append(0.5)

        # Business profile match
        if business_profile and business_profile.embedding and tender.embedding:
            profile_score = self.embedding_service.compute_similarity(
                list(business_profile.embedding), list(tender.embedding)
            )
            scores.append(profile_score)
            weights.append(0.3)

            # NIC code match bonus
            if business_profile.primary_nic_code and tender.nic_code:
                if business_profile.primary_nic_code == tender.nic_code:
                    scores.append(1.0)
                    weights.append(0.15)
                elif tender.nic_code.startswith(
                    business_profile.primary_nic_code[:2]
                ):
                    scores.append(0.7)
                    weights.append(0.15)

            # Location match bonus
            if business_profile.state and tender.state:
                if business_profile.state.lower() == tender.state.lower():
                    scores.append(1.0)
                    weights.append(0.05)

        if not scores:
            return 0.7  # Default score when no embedding comparison possible

        # Weighted average
        total_weight = sum(weights)
        weighted_score = sum(s * w for s, w in zip(scores, weights)) / total_weight

        return round(weighted_score, 3)

    def _get_match_reasons(
        self, tender: Tender, score: float, query: TenderSearchQuery
    ) -> List[str]:
        """Generate human-readable match reasons."""
        reasons = []

        if score >= 0.8:
            reasons.append("High relevance to your search")
        elif score >= 0.6:
            reasons.append("Good match for your criteria")

        if query.nic_codes and tender.nic_code in query.nic_codes:
            reasons.append(f"Matches NIC code: {tender.nic_code}")

        if query.state and tender.state:
            if query.state.lower() in tender.state.lower():
                reasons.append(f"Located in {tender.state}")

        if tender.submission_deadline:
            days_left = (tender.submission_deadline - datetime.utcnow()).days
            if days_left <= 7:
                reasons.append(f"Deadline in {days_left} days")

        return reasons

    async def get_similar_tenders(
        self, tender_id: int, limit: int = 5
    ) -> List[TenderWithScore]:
        """Find similar tenders based on embedding similarity."""
        # Get the reference tender
        stmt = select(Tender).where(Tender.id == tender_id)
        result = await self.db.execute(stmt)
        tender = result.scalar_one_or_none()

        if not tender or not tender.embedding:
            return []

        # Find similar tenders
        stmt = (
            select(Tender)
            .where(
                and_(
                    Tender.id != tender_id,
                    Tender.status == "active",
                    Tender.submission_deadline >= datetime.utcnow(),
                )
            )
            .limit(100)
        )
        result = await self.db.execute(stmt)
        candidates = result.scalars().all()

        # Calculate similarities
        similar = []
        for candidate in candidates:
            if candidate.embedding:
                score = self.embedding_service.compute_similarity(
                    list(tender.embedding), list(candidate.embedding)
                )
                if score >= settings.SIMILARITY_THRESHOLD:
                    similar.append((candidate, score))

        # Sort and limit
        similar.sort(key=lambda x: x[1], reverse=True)
        similar = similar[:limit]

        # Convert to response format
        results = []
        for t, score in similar:
            results.append(
                TenderWithScore(
                    id=t.id,
                    external_id=t.external_id,
                    title=t.title,
                    description=t.description,
                    organization=t.organization,
                    department=t.department,
                    tender_type=t.tender_type,
                    category=t.category,
                    nic_code=t.nic_code,
                    estimated_value=t.estimated_value,
                    location=t.location,
                    state=t.state,
                    publish_date=t.publish_date,
                    submission_deadline=t.submission_deadline,
                    opening_date=t.opening_date,
                    status=t.status,
                    source=t.source,
                    source_url=t.source_url,
                    eligibility_criteria=t.eligibility_criteria,
                    emd_amount=t.emd_amount,
                    tender_fee=t.tender_fee,
                    keywords=t.keywords,
                    summary=t.summary,
                    created_at=t.created_at,
                    match_score=score,
                )
            )

        return results

    async def search_by_nic_code(
        self, nic_code: str, page: int = 1, page_size: int = 20
    ) -> Tuple[List[TenderWithScore], int]:
        """Search tenders by NIC code."""
        # Find tenders with exact or related NIC codes
        stmt = (
            select(Tender)
            .where(
                and_(
                    or_(
                        Tender.nic_code == nic_code,
                        Tender.nic_code.startswith(nic_code[:2]),  # Same division
                    ),
                    Tender.status == "active",
                    or_(
                        Tender.submission_deadline >= datetime.utcnow(),
                        Tender.submission_deadline.is_(None),
                    ),
                )
            )
            .order_by(Tender.submission_deadline.asc())
        )

        result = await self.db.execute(stmt)
        tenders = result.scalars().all()

        # Score based on NIC code match
        scored = []
        for tender in tenders:
            if tender.nic_code == nic_code:
                score = 1.0
            elif tender.nic_code and tender.nic_code.startswith(nic_code[:3]):
                score = 0.8
            elif tender.nic_code and tender.nic_code.startswith(nic_code[:2]):
                score = 0.6
            else:
                score = 0.4
            scored.append((tender, score))

        scored.sort(key=lambda x: (-x[1], x[0].submission_deadline or datetime.max))

        # Pagination
        total = len(scored)
        start = (page - 1) * page_size
        end = start + page_size
        paginated = scored[start:end]

        results = []
        for tender, score in paginated:
            results.append(
                TenderWithScore(
                    id=tender.id,
                    external_id=tender.external_id,
                    title=tender.title,
                    description=tender.description,
                    organization=tender.organization,
                    department=tender.department,
                    tender_type=tender.tender_type,
                    category=tender.category,
                    nic_code=tender.nic_code,
                    estimated_value=tender.estimated_value,
                    location=tender.location,
                    state=tender.state,
                    publish_date=tender.publish_date,
                    submission_deadline=tender.submission_deadline,
                    opening_date=tender.opening_date,
                    status=tender.status,
                    source=tender.source,
                    source_url=tender.source_url,
                    eligibility_criteria=tender.eligibility_criteria,
                    emd_amount=tender.emd_amount,
                    tender_fee=tender.tender_fee,
                    keywords=tender.keywords,
                    summary=tender.summary,
                    created_at=tender.created_at,
                    match_score=score,
                    match_reasons=[f"NIC Code match: {tender.nic_code}"],
                )
            )

        return results, total
