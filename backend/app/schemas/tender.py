"""Pydantic schemas for tender-related data."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class NICCodeBase(BaseModel):
    """Base schema for NIC codes."""

    code: str
    section: str
    division: str
    description: str


class NICCodeResponse(NICCodeBase):
    """Response schema for NIC code."""

    id: int
    group_code: Optional[str] = None
    class_code: Optional[str] = None
    parent_code: Optional[str] = None

    class Config:
        from_attributes = True


class TenderBase(BaseModel):
    """Base schema for tender data."""

    title: str
    description: Optional[str] = None
    organization: Optional[str] = None
    department: Optional[str] = None
    tender_type: Optional[str] = None
    category: Optional[str] = None
    nic_code: Optional[str] = None
    estimated_value: Optional[float] = None
    location: Optional[str] = None
    state: Optional[str] = None


class TenderCreate(TenderBase):
    """Schema for creating a tender."""

    external_id: str
    publish_date: Optional[datetime] = None
    submission_deadline: Optional[datetime] = None
    source: str
    source_url: Optional[str] = None
    eligibility_criteria: Optional[str] = None
    emd_amount: Optional[float] = None
    tender_fee: Optional[float] = None


class TenderResponse(TenderBase):
    """Response schema for tender."""

    id: int
    external_id: str
    publish_date: Optional[datetime] = None
    submission_deadline: Optional[datetime] = None
    opening_date: Optional[datetime] = None
    status: str
    source: Optional[str] = None
    source_url: Optional[str] = None
    documents: Optional[Dict[str, Any]] = None
    eligibility_criteria: Optional[str] = None
    emd_amount: Optional[float] = None
    tender_fee: Optional[float] = None
    contact_info: Optional[Dict[str, Any]] = None
    keywords: Optional[List[str]] = None
    summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TenderWithScore(TenderResponse):
    """Tender response with match score."""

    match_score: float = Field(..., ge=0, le=1)
    match_reasons: Optional[List[str]] = None


class TenderSearchQuery(BaseModel):
    """Search query parameters for tenders."""

    query: Optional[str] = None
    nic_codes: Optional[List[str]] = None
    state: Optional[str] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    deadline_after: Optional[datetime] = None
    deadline_before: Optional[datetime] = None
    tender_type: Optional[str] = None
    status: Optional[str] = "active"
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class TenderSearchResponse(BaseModel):
    """Response for tender search."""

    results: List[TenderWithScore]
    total: int
    page: int
    page_size: int
    query_interpretation: Optional[str] = None


class ContractAwardResponse(BaseModel):
    """Response schema for contract award."""

    id: int
    external_id: str
    title: Optional[str] = None
    organization: Optional[str] = None
    awardee_name: Optional[str] = None
    awardee_location: Optional[str] = None
    contract_value: Optional[float] = None
    currency: str
    award_date: Optional[datetime] = None
    nic_code: Optional[str] = None
    source: Optional[str] = None

    class Config:
        from_attributes = True


class OpportunityAnalysisRequest(BaseModel):
    """Request for AI analysis of an opportunity."""

    tender_id: int
    questions: Optional[List[str]] = None
    analysis_type: str = "comprehensive"


class OpportunityAnalysisResponse(BaseModel):
    """Response with AI analysis of an opportunity."""

    tender_id: int
    summary: str
    key_requirements: List[str]
    eligibility_analysis: str
    estimated_competition: Optional[str] = None
    recommended_actions: List[str]
    risks: List[str]
    match_assessment: Optional[str] = None
    answers: Optional[Dict[str, str]] = None
