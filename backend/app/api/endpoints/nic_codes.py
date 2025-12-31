"""NIC code endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_db
from app.models.database import NICCode
from app.schemas.tender import NICCodeResponse

router = APIRouter()


@router.get("/", response_model=List[NICCodeResponse])
async def list_nic_codes(
    section: Optional[str] = Query(None, description="Filter by section"),
    division: Optional[str] = Query(None, description="Filter by division"),
    search: Optional[str] = Query(None, description="Search in description"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> List[NICCode]:
    """List NIC codes with optional filtering."""
    stmt = select(NICCode)

    if section:
        stmt = stmt.where(NICCode.section == section)
    if division:
        stmt = stmt.where(NICCode.division == division)
    if search:
        stmt = stmt.where(func.lower(NICCode.description).contains(search.lower()))

    stmt = stmt.order_by(NICCode.code).offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{code}", response_model=NICCodeResponse)
async def get_nic_code(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> NICCode:
    """Get NIC code details."""
    result = await db.execute(select(NICCode).where(NICCode.code == code))
    nic = result.scalar_one_or_none()

    if not nic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NIC code not found",
        )

    return nic


@router.get("/{code}/children", response_model=List[NICCodeResponse])
async def get_nic_code_children(
    code: str,
    db: AsyncSession = Depends(get_db),
) -> List[NICCode]:
    """Get child NIC codes (more specific classifications)."""
    result = await db.execute(
        select(NICCode)
        .where(NICCode.parent_code == code)
        .order_by(NICCode.code)
    )
    return result.scalars().all()


@router.get("/sections/list", response_model=List[dict])
async def list_sections(
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    """List all NIC sections."""
    result = await db.execute(
        select(NICCode.section, func.min(NICCode.description))
        .where(func.length(NICCode.code) == 1)
        .group_by(NICCode.section)
        .order_by(NICCode.section)
    )

    sections = []
    for row in result:
        sections.append({
            "section": row[0],
            "description": row[1] if row[1] else f"Section {row[0]}",
        })

    return sections
