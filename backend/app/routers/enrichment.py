"""
Domain Enrichment API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import Certificate
from app.services import DomainEnrichmentService
from app.schemas import CertificateDetail
from app.auth import get_current_active_user, get_optional_current_user, User
from app.elasticsearch_client import es_client

router = APIRouter(prefix="/enrichment", tags=["Enrichment"])


@router.post("/certificate/{certificate_id}")
async def trigger_certificate_enrichment(
    certificate_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Trigger enrichment for a specific certificate"""
    # Check if certificate exists
    cert = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")

    # Create enrichment service
    service = DomainEnrichmentService(db, es_client)

    # Add enrichment task to background
    async def enrich_task():
        await service.enrich_certificate(certificate_id)

    background_tasks.add_task(enrich_task)

    return {
        "message": f"Enrichment triggered for certificate {certificate_id}",
        "certificate_id": certificate_id,
        "domain": cert.domain
    }


@router.post("/batch")
async def trigger_batch_enrichment(
    batch_size: int = 10,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Trigger batch enrichment of pending certificates"""
    service = DomainEnrichmentService(db, es_client)

    async def batch_enrich_task():
        await service.enrich_pending_certificates(batch_size)

    background_tasks.add_task(batch_enrich_task)

    return {
        "message": f"Batch enrichment triggered for up to {batch_size} certificates",
        "batch_size": batch_size
    }


@router.get("/status/{certificate_id}")
async def get_enrichment_status(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """Get enrichment status for a specific certificate"""
    cert = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")

    return {
        "certificate_id": certificate_id,
        "domain": cert.domain,
        "enrichment_status": cert.enrichment_status,
        "ip_address": cert.ip_address,
        "reverse_dns": cert.reverse_dns,
        "domain_info": cert.domain_info,
        "enriched_at": cert.enriched_at
    }


@router.get("/stats")
async def get_enrichment_stats(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """Get enrichment statistics"""
    from sqlalchemy import func

    total = db.query(func.count(Certificate.id)).scalar()
    pending = db.query(func.count(Certificate.id)).filter(
        Certificate.enrichment_status == 'pending'
    ).scalar()
    processing = db.query(func.count(Certificate.id)).filter(
        Certificate.enrichment_status == 'processing'
    ).scalar()
    completed = db.query(func.count(Certificate.id)).filter(
        Certificate.enrichment_status == 'completed'
    ).scalar()
    failed = db.query(func.count(Certificate.id)).filter(
        Certificate.enrichment_status == 'failed'
    ).scalar()

    return {
        "total_certificates": total or 0,
        "pending": pending or 0,
        "processing": processing or 0,
        "completed": completed or 0,
        "failed": failed or 0,
        "completion_rate": round((completed / total * 100), 2) if total > 0 else 0
    }
