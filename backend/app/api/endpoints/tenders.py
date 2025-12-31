"""Tender-related API endpoints."""

from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_db, get_current_user
from app.models.database import Tender, User, BusinessProfile, SearchHistory
from app.schemas.tender import (
    TenderResponse,
    TenderWithScore,
    TenderSearchQuery,
    TenderSearchResponse,
    OpportunityAnalysisRequest,
    OpportunityAnalysisResponse,
)
from app.services.search_service import SearchService
from app.services.llm_service import get_llm_service

router = APIRouter()


@router.get("/", response_model=TenderSearchResponse)
async def search_tenders(
    query: Optional[str] = Query(None, description="Natural language search query"),
    nic_codes: Optional[str] = Query(None, description="Comma-separated NIC codes"),
    state: Optional[str] = Query(None, description="State filter"),
    min_value: Optional[float] = Query(None, description="Minimum tender value"),
    max_value: Optional[float] = Query(None, description="Maximum tender value"),
    deadline_after: Optional[datetime] = Query(None, description="Deadline after date"),
    deadline_before: Optional[datetime] = Query(None, description="Deadline before date"),
    tender_type: Optional[str] = Query(None, description="Tender type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Results per page"),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
) -> TenderSearchResponse:
    """Search tenders with natural language and filters."""
    # Parse NIC codes
    nic_code_list = None
    if nic_codes:
        nic_code_list = [c.strip() for c in nic_codes.split(",")]

    # Build search query
    search_query = TenderSearchQuery(
        query=query,
        nic_codes=nic_code_list,
        state=state,
        min_value=min_value,
        max_value=max_value,
        deadline_after=deadline_after,
        deadline_before=deadline_before,
        tender_type=tender_type,
        page=page,
        page_size=page_size,
    )

    # Get business profile if user is authenticated
    business_profile = None
    if current_user:
        result = await db.execute(
            select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
        )
        business_profile = result.scalar_one_or_none()

        # Log search history
        history = SearchHistory(
            user_id=current_user.id,
            query=query or "",
            filters={
                "nic_codes": nic_code_list,
                "state": state,
                "min_value": min_value,
                "max_value": max_value,
            },
        )
        db.add(history)

    # Execute search
    search_service = SearchService(db)
    results, total, query_interpretation = await search_service.search_tenders(
        search_query, business_profile
    )

    # Update search history with results count
    if current_user:
        history.results_count = total

    return TenderSearchResponse(
        results=results,
        total=total,
        page=page,
        page_size=page_size,
        query_interpretation=query_interpretation,
    )


@router.get("/nic/{nic_code}", response_model=TenderSearchResponse)
async def search_by_nic_code(
    nic_code: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> TenderSearchResponse:
    """Search tenders by NIC code."""
    search_service = SearchService(db)
    results, total = await search_service.search_by_nic_code(nic_code, page, page_size)

    return TenderSearchResponse(
        results=results,
        total=total,
        page=page,
        page_size=page_size,
        query_interpretation=f"Tenders matching NIC code: {nic_code}",
    )


@router.get("/{tender_id}", response_model=TenderResponse)
async def get_tender(
    tender_id: int,
    db: AsyncSession = Depends(get_db),
) -> Tender:
    """Get tender details by ID."""
    result = await db.execute(select(Tender).where(Tender.id == tender_id))
    tender = result.scalar_one_or_none()

    if not tender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tender not found",
        )

    return tender


@router.get("/{tender_id}/similar", response_model=List[TenderWithScore])
async def get_similar_tenders(
    tender_id: int,
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
) -> List[TenderWithScore]:
    """Get similar tenders based on embedding similarity."""
    search_service = SearchService(db)
    return await search_service.get_similar_tenders(tender_id, limit)


@router.post("/{tender_id}/analyze", response_model=OpportunityAnalysisResponse)
async def analyze_opportunity(
    tender_id: int,
    request: Optional[OpportunityAnalysisRequest] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
) -> OpportunityAnalysisResponse:
    """Get AI analysis of a tender opportunity."""
    # Get tender
    result = await db.execute(select(Tender).where(Tender.id == tender_id))
    tender = result.scalar_one_or_none()

    if not tender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tender not found",
        )

    # Get business profile if authenticated
    business_profile_data = None
    if current_user:
        result = await db.execute(
            select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
        )
        profile = result.scalar_one_or_none()
        if profile:
            business_profile_data = {
                "company_name": profile.company_name,
                "description": profile.description,
                "primary_nic_code": profile.primary_nic_code,
                "capabilities": profile.capabilities,
                "certifications": profile.certifications,
                "turnover_range": profile.turnover_range,
                "state": profile.state,
                "city": profile.city,
            }

    # Prepare tender data
    tender_data = {
        "title": tender.title,
        "description": tender.description,
        "organization": tender.organization,
        "department": tender.department,
        "category": tender.category,
        "estimated_value": tender.estimated_value,
        "submission_deadline": str(tender.submission_deadline) if tender.submission_deadline else None,
        "eligibility_criteria": tender.eligibility_criteria,
        "emd_amount": tender.emd_amount,
        "tender_fee": tender.tender_fee,
        "state": tender.state,
        "location": tender.location,
    }

    # Get AI analysis
    llm = get_llm_service()
    questions = request.questions if request else None

    try:
        analysis = llm.analyze_opportunity(
            tender_data, business_profile_data, questions
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI analysis unavailable: {str(e)}",
        )

    return OpportunityAnalysisResponse(
        tender_id=tender_id,
        summary=analysis.get("summary", ""),
        key_requirements=analysis.get("key_requirements", []),
        eligibility_analysis=analysis.get("eligibility_analysis", ""),
        estimated_competition=analysis.get("estimated_competition"),
        recommended_actions=analysis.get("recommended_actions", []),
        risks=analysis.get("risks", []),
        match_assessment=analysis.get("match_assessment"),
        answers=analysis.get("answers"),
    )
