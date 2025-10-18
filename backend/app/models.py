from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, Index
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String(255), index=True, nullable=False)
    all_domains = Column(JSON, nullable=True)  # List of all domains in cert
    issuer = Column(String(255), index=True)
    subject = Column(Text)
    not_before = Column(DateTime(timezone=True))
    not_after = Column(DateTime(timezone=True))
    serial_number = Column(String(255))
    fingerprint = Column(String(255), unique=True, index=True)
    is_wildcard = Column(Boolean, default=False, index=True)
    cert_index = Column(String(255))  # CertStream index
    raw_data = Column(JSON)  # Store raw certificate data

    # IP and domain enrichment data
    ip_address = Column(String(45), index=True)  # IPv4 or IPv6
    reverse_dns = Column(JSON)  # List of reverse DNS domains
    domain_info = Column(JSON)  # Additional domain information (registrar, etc.)
    enrichment_status = Column(String(50), default='pending')  # pending, processing, completed, failed
    enriched_at = Column(DateTime(timezone=True))

    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    # Indexes for better search performance
    __table_args__ = (
        Index('idx_domain_created', 'domain', 'created_at'),
        Index('idx_issuer_created', 'issuer', 'created_at'),
        Index('idx_wildcard_created', 'is_wildcard', 'created_at'),
    )


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    query = Column(Text, nullable=False)
    results_count = Column(Integer)
    search_time_ms = Column(Integer)  # Search execution time in milliseconds
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
