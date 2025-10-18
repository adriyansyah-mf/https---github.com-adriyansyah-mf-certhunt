from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=256)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


# Certificate Schemas
class CertificateBase(BaseModel):
    domain: str
    all_domains: Optional[List[str]] = None
    issuer: Optional[str] = None
    subject: Optional[str] = None
    not_before: Optional[datetime] = None
    not_after: Optional[datetime] = None
    serial_number: Optional[str] = None
    fingerprint: Optional[str] = None
    is_wildcard: bool = False


class CertificateCreate(CertificateBase):
    cert_index: Optional[str] = None
    raw_data: Optional[dict] = None


class CertificateResponse(CertificateBase):
    id: int
    created_at: datetime
    ip_address: Optional[str] = None
    enrichment_status: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class CertificateDetail(CertificateResponse):
    raw_data: Optional[dict] = None
    reverse_dns: Optional[List[str]] = None
    domain_info: Optional[dict] = None
    enriched_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# Search Schemas
class SearchQuery(BaseModel):
    query: str = Field(..., min_length=1, description="Search query with optional operators")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort_by: Optional[str] = Field(default="created_at", description="Field to sort by")
    sort_order: Optional[str] = Field(default="desc", description="Sort order: asc or desc")


class SearchResult(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[CertificateResponse]
    search_time_ms: int


# Search History Schemas
class SearchHistoryResponse(BaseModel):
    id: int
    query: str
    results_count: Optional[int]
    search_time_ms: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Stats Schemas
class StatsResponse(BaseModel):
    total_certificates: int
    total_users: int
    certificates_today: int
    certificates_this_week: int
    unique_domains: int
    wildcard_certificates: int
