"""User and business profile endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_db, get_current_active_user
from app.models.database import User, BusinessProfile, SavedOpportunity, SearchHistory, Tender
from app.schemas.user import (
    UserResponse,
    BusinessProfileCreate,
    BusinessProfileUpdate,
    BusinessProfileResponse,
    SavedOpportunityCreate,
    SavedOpportunityUpdate,
    SavedOpportunityResponse,
    SearchHistoryResponse,
)
from app.schemas.tender import TenderWithScore
from app.services.embedding_service import get_embedding_service
from app.services.llm_service import get_llm_service

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Get current user information."""
    return current_user


@router.get("/me/profile", response_model=Optional[BusinessProfileResponse])
async def get_business_profile(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Optional[BusinessProfile]:
    """Get current user's business profile."""
    result = await db.execute(
        select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
    )
    return result.scalar_one_or_none()


@router.post("/me/profile", response_model=BusinessProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_business_profile(
    profile_data: BusinessProfileCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> BusinessProfile:
    """Create business profile for current user."""
    # Check if profile exists
    result = await db.execute(
        select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Business profile already exists. Use PUT to update.",
        )

    # Create embedding for the profile
    embedding_service = get_embedding_service()
    profile_text = embedding_service.create_business_profile_text(
        company_name=profile_data.company_name,
        description=profile_data.description,
        capabilities=profile_data.capabilities,
        nic_description=None,  # TODO: Look up NIC description
        certifications=profile_data.certifications,
    )
    embedding = embedding_service.embed_text(profile_text)

    # Create profile
    profile = BusinessProfile(
        user_id=current_user.id,
        company_name=profile_data.company_name,
        description=profile_data.description,
        primary_nic_code=profile_data.primary_nic_code,
        secondary_nic_codes=profile_data.secondary_nic_codes,
        registration_number=profile_data.registration_number,
        gstin=profile_data.gstin,
        pan=profile_data.pan,
        turnover_range=profile_data.turnover_range,
        employee_count=profile_data.employee_count,
        year_established=profile_data.year_established,
        certifications=profile_data.certifications,
        past_contracts=profile_data.past_contracts,
        capabilities=profile_data.capabilities,
        state=profile_data.state,
        city=profile_data.city,
        embedding=embedding,
    )
    db.add(profile)
    await db.flush()
    await db.refresh(profile)

    return profile


@router.put("/me/profile", response_model=BusinessProfileResponse)
async def update_business_profile(
    profile_data: BusinessProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> BusinessProfile:
    """Update business profile for current user."""
    result = await db.execute(
        select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business profile not found. Create one first.",
        )

    # Update fields
    update_data = profile_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    # Update embedding
    embedding_service = get_embedding_service()
    profile_text = embedding_service.create_business_profile_text(
        company_name=profile.company_name,
        description=profile.description,
        capabilities=profile.capabilities,
        nic_description=None,
        certifications=profile.certifications,
    )
    profile.embedding = embedding_service.embed_text(profile_text)

    await db.flush()
    await db.refresh(profile)

    return profile


@router.post("/me/profile/suggest-nic", response_model=List[dict])
async def suggest_nic_codes(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """Suggest NIC codes based on business profile."""
    result = await db.execute(
        select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business profile not found",
        )

    llm = get_llm_service()
    try:
        suggestions = llm.suggest_nic_codes(
            business_description=profile.description or profile.company_name,
            capabilities=profile.capabilities,
        )
        return suggestions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"NIC code suggestion unavailable: {str(e)}",
        )


@router.get("/me/saved", response_model=List[SavedOpportunityResponse])
async def get_saved_opportunities(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> List[SavedOpportunity]:
    """Get user's saved opportunities."""
    result = await db.execute(
        select(SavedOpportunity)
        .where(SavedOpportunity.user_id == current_user.id)
        .order_by(SavedOpportunity.created_at.desc())
    )
    return result.scalars().all()


@router.post("/me/saved", response_model=SavedOpportunityResponse, status_code=status.HTTP_201_CREATED)
async def save_opportunity(
    data: SavedOpportunityCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> SavedOpportunity:
    """Save an opportunity for later."""
    # Check if tender exists
    result = await db.execute(select(Tender).where(Tender.id == data.tender_id))
    tender = result.scalar_one_or_none()
    if not tender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tender not found",
        )

    # Check if already saved
    result = await db.execute(
        select(SavedOpportunity).where(
            SavedOpportunity.user_id == current_user.id,
            SavedOpportunity.tender_id == data.tender_id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Opportunity already saved",
        )

    # Calculate match score if user has profile
    match_score = None
    result = await db.execute(
        select(BusinessProfile).where(BusinessProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if profile and profile.embedding and tender.embedding:
        embedding_service = get_embedding_service()
        match_score = embedding_service.compute_similarity(
            list(profile.embedding), list(tender.embedding)
        )

    # Save opportunity
    saved = SavedOpportunity(
        user_id=current_user.id,
        tender_id=data.tender_id,
        notes=data.notes,
        match_score=match_score,
    )
    db.add(saved)
    await db.flush()
    await db.refresh(saved)

    return saved


@router.put("/me/saved/{saved_id}", response_model=SavedOpportunityResponse)
async def update_saved_opportunity(
    saved_id: int,
    data: SavedOpportunityUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> SavedOpportunity:
    """Update a saved opportunity."""
    result = await db.execute(
        select(SavedOpportunity).where(
            SavedOpportunity.id == saved_id,
            SavedOpportunity.user_id == current_user.id,
        )
    )
    saved = result.scalar_one_or_none()

    if not saved:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved opportunity not found",
        )

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(saved, field, value)

    await db.flush()
    await db.refresh(saved)

    return saved


@router.delete("/me/saved/{saved_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_saved_opportunity(
    saved_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove a saved opportunity."""
    result = await db.execute(
        select(SavedOpportunity).where(
            SavedOpportunity.id == saved_id,
            SavedOpportunity.user_id == current_user.id,
        )
    )
    saved = result.scalar_one_or_none()

    if not saved:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved opportunity not found",
        )

    await db.delete(saved)


@router.get("/me/history", response_model=List[SearchHistoryResponse])
async def get_search_history(
    limit: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> List[SearchHistory]:
    """Get user's search history."""
    result = await db.execute(
        select(SearchHistory)
        .where(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
