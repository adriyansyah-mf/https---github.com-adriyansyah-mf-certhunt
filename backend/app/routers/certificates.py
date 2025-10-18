from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Certificate
from app.schemas import CertificateResponse, CertificateDetail, StatsResponse
from app.redis_client import get_redis, RedisClient

router = APIRouter(prefix="/certificates", tags=["Certificates"])


@router.get("/latest", response_model=List[CertificateResponse])
async def get_latest_certificates(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """Get latest certificates"""
    cache_key = f"latest_certs:{limit}"
    cached = await redis.get(cache_key)
    if cached:
        return cached

    certificates = (
        db.query(Certificate)
        .order_by(desc(Certificate.created_at))
        .limit(limit)
        .all()
    )

    result = [CertificateResponse.model_validate(cert) for cert in certificates]

    # Cache for 30 seconds
    await redis.set(cache_key, [r.model_dump() for r in result], expire=30)

    return result


@router.get("/stats", response_model=StatsResponse)
async def get_statistics(
    db: Session = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """Get platform statistics"""
    cache_key = "stats"
    cached = await redis.get(cache_key)
    if cached:
        return cached

    # Total certificates
    total_certs = db.query(func.count(Certificate.id)).scalar()

    # Total users
    from app.models import User
    total_users = db.query(func.count(User.id)).scalar()

    # Certificates today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    certs_today = (
        db.query(func.count(Certificate.id))
        .filter(Certificate.created_at >= today_start)
        .scalar()
    )

    # Certificates this week
    week_start = today_start - timedelta(days=today_start.weekday())
    certs_week = (
        db.query(func.count(Certificate.id))
        .filter(Certificate.created_at >= week_start)
        .scalar()
    )

    # Unique domains
    unique_domains = db.query(func.count(func.distinct(Certificate.domain))).scalar()

    # Wildcard certificates
    wildcard_certs = (
        db.query(func.count(Certificate.id))
        .filter(Certificate.is_wildcard == True)
        .scalar()
    )

    stats = StatsResponse(
        total_certificates=total_certs or 0,
        total_users=total_users or 0,
        certificates_today=certs_today or 0,
        certificates_this_week=certs_week or 0,
        unique_domains=unique_domains or 0,
        wildcard_certificates=wildcard_certs or 0
    )

    # Cache for 1 minute
    await redis.set(cache_key, stats.model_dump(), expire=60)

    return stats


@router.get("/{certificate_id}", response_model=CertificateDetail)
async def get_certificate(
    certificate_id: int,
    db: Session = Depends(get_db)
):
    """Get certificate details by ID"""
    certificate = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")

    return certificate
