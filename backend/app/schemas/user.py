"""Pydantic schemas for user-related data."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema."""

    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user registration."""

    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str


class UserResponse(UserBase):
    """Response schema for user."""

    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data."""

    email: Optional[str] = None
    user_id: Optional[int] = None


class BusinessProfileBase(BaseModel):
    """Base business profile schema."""

    company_name: str
    description: Optional[str] = None
    primary_nic_code: Optional[str] = None
    secondary_nic_codes: Optional[List[str]] = None
    registration_number: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    turnover_range: Optional[str] = None
    employee_count: Optional[int] = None
    year_established: Optional[int] = None
    certifications: Optional[List[str]] = None
    capabilities: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None


class BusinessProfileCreate(BusinessProfileBase):
    """Schema for creating a business profile."""

    past_contracts: Optional[List[Dict[str, Any]]] = None


class BusinessProfileUpdate(BaseModel):
    """Schema for updating a business profile."""

    company_name: Optional[str] = None
    description: Optional[str] = None
    primary_nic_code: Optional[str] = None
    secondary_nic_codes: Optional[List[str]] = None
    registration_number: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    turnover_range: Optional[str] = None
    employee_count: Optional[int] = None
    year_established: Optional[int] = None
    certifications: Optional[List[str]] = None
    capabilities: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    past_contracts: Optional[List[Dict[str, Any]]] = None


class BusinessProfileResponse(BusinessProfileBase):
    """Response schema for business profile."""

    id: int
    user_id: int
    past_contracts: Optional[List[Dict[str, Any]]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SavedOpportunityCreate(BaseModel):
    """Schema for saving an opportunity."""

    tender_id: int
    notes: Optional[str] = None


class SavedOpportunityUpdate(BaseModel):
    """Schema for updating a saved opportunity."""

    notes: Optional[str] = None
    status: Optional[str] = None


class SavedOpportunityResponse(BaseModel):
    """Response schema for saved opportunity."""

    id: int
    tender_id: int
    notes: Optional[str] = None
    match_score: Optional[float] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SearchHistoryResponse(BaseModel):
    """Response schema for search history."""

    id: int
    query: str
    filters: Optional[Dict[str, Any]] = None
    results_count: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
