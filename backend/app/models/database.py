"""Database models for TenderDoot."""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    JSON,
    Index,
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.dialects.postgresql import ARRAY
from pgvector.sqlalchemy import Vector
from datetime import datetime

Base = declarative_base()


class NICCode(Base):
    """National Industrial Classification codes for India."""

    __tablename__ = "nic_codes"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, index=True, nullable=False)
    section = Column(String(5), nullable=False)
    division = Column(String(5), nullable=False)
    group_code = Column(String(5))
    class_code = Column(String(5))
    description = Column(Text, nullable=False)
    parent_code = Column(String(10), ForeignKey("nic_codes.code"), nullable=True)
    embedding = Column(Vector(384))

    # Relationships
    tenders = relationship("Tender", back_populates="nic_code")
    business_profiles = relationship("BusinessProfile", back_populates="primary_nic")


class User(Base):
    """User accounts for the platform."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    business_profile = relationship("BusinessProfile", back_populates="user", uselist=False)
    search_history = relationship("SearchHistory", back_populates="user")
    saved_opportunities = relationship("SavedOpportunity", back_populates="user")


class BusinessProfile(Base):
    """Business profile for matching with tenders."""

    __tablename__ = "business_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    company_name = Column(String(255), nullable=False)
    description = Column(Text)
    primary_nic_code = Column(String(10), ForeignKey("nic_codes.code"))
    secondary_nic_codes = Column(ARRAY(String(10)))
    registration_number = Column(String(100))
    gstin = Column(String(15))
    pan = Column(String(10))
    turnover_range = Column(String(50))
    employee_count = Column(Integer)
    year_established = Column(Integer)
    certifications = Column(ARRAY(String(255)))
    past_contracts = Column(JSON)
    capabilities = Column(Text)
    state = Column(String(100))
    city = Column(String(100))
    embedding = Column(Vector(384))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="business_profile")
    primary_nic = relationship("NICCode", back_populates="business_profiles")


class Tender(Base):
    """Government tender/opportunity records."""

    __tablename__ = "tenders"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(100), unique=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    organization = Column(String(500))
    department = Column(String(500))
    tender_type = Column(String(100))
    category = Column(String(255))
    nic_code = Column(String(10), ForeignKey("nic_codes.code"))
    estimated_value = Column(Float)
    currency = Column(String(10), default="INR")
    location = Column(String(255))
    state = Column(String(100))
    publish_date = Column(DateTime)
    submission_deadline = Column(DateTime)
    opening_date = Column(DateTime)
    status = Column(String(50), default="active")
    source = Column(String(100))
    source_url = Column(String(1000))
    documents = Column(JSON)
    eligibility_criteria = Column(Text)
    emd_amount = Column(Float)
    tender_fee = Column(Float)
    contact_info = Column(JSON)
    keywords = Column(ARRAY(String(100)))
    summary = Column(Text)
    embedding = Column(Vector(384))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    nic_code_rel = relationship("NICCode", back_populates="tenders")

    __table_args__ = (
        Index("idx_tender_deadline", "submission_deadline"),
        Index("idx_tender_status", "status"),
        Index("idx_tender_nic", "nic_code"),
    )


class ContractAward(Base):
    """Historical contract awards for analysis."""

    __tablename__ = "contract_awards"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(100), unique=True, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=True)
    title = Column(String(500))
    organization = Column(String(500))
    awardee_name = Column(String(500))
    awardee_location = Column(String(255))
    contract_value = Column(Float)
    currency = Column(String(10), default="INR")
    award_date = Column(DateTime)
    nic_code = Column(String(10))
    source = Column(String(100))
    source_url = Column(String(1000))
    embedding = Column(Vector(384))
    created_at = Column(DateTime, default=datetime.utcnow)


class SearchHistory(Base):
    """User search history for personalization."""

    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    query = Column(Text, nullable=False)
    filters = Column(JSON)
    results_count = Column(Integer)
    clicked_results = Column(ARRAY(Integer))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="search_history")


class SavedOpportunity(Base):
    """User's saved/bookmarked opportunities."""

    __tablename__ = "saved_opportunities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=False)
    notes = Column(Text)
    match_score = Column(Float)
    status = Column(String(50), default="saved")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="saved_opportunities")
    tender = relationship("Tender")
