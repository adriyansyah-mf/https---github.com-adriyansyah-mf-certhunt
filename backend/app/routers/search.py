from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
import time
from app.database import get_db
from app.models import User, SearchHistory
from app.schemas import SearchQuery, SearchResult, CertificateResponse, SearchHistoryResponse
from app.elasticsearch_client import get_elasticsearch, ElasticsearchClient
from app.redis_client import get_redis, RedisClient
from app.auth import get_optional_current_user

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResult)
async def search_certificates(
    search: SearchQuery,
    db: Session = Depends(get_db),
    es: ElasticsearchClient = Depends(get_elasticsearch),
    redis: RedisClient = Depends(get_redis),
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """
    Search certificates with advanced query syntax

    Supported operators:
    - domain:example.com - Search specific domain
    - subdomain:*.example.com - Search subdomains
    - issuer:"Let's Encrypt" - Search by issuer
    - wildcard:true - Only wildcard certificates
    - date:2024-01-01..2024-12-31 - Date range
    - org:"Company Name" - Search by organization
    """
    start_time = time.time()

    # Check cache first
    cache_key = await redis.get_cache_key(
        "search",
        search.query,
        search.page,
        search.page_size,
        search.sort_by,
        search.sort_order
    )

    cached_result = await redis.get(cache_key)
    if cached_result:
        return cached_result

    # Search in Elasticsearch
    es_result = await es.search_certificates(
        query=search.query,
        page=search.page,
        page_size=search.page_size,
        sort_by=search.sort_by,
        sort_order=search.sort_order
    )

    # Build response
    certificates = []
    for hit in es_result["hits"]:
        certificates.append(CertificateResponse(
            id=int(hit["id"]),
            domain=hit["domain"],
            all_domains=hit.get("all_domains"),
            issuer=hit.get("issuer"),
            subject=hit.get("subject"),
            not_before=hit.get("not_before"),
            not_after=hit.get("not_after"),
            serial_number=hit.get("serial_number"),
            fingerprint=hit.get("fingerprint"),
            is_wildcard=hit.get("is_wildcard", False),
            created_at=hit["created_at"]
        ))

    search_time_ms = int((time.time() - start_time) * 1000)

    result = SearchResult(
        total=es_result["total"],
        page=search.page,
        page_size=search.page_size,
        results=certificates,
        search_time_ms=search_time_ms
    )

    # Cache result for 5 minutes
    await redis.set(cache_key, result.model_dump(), expire=300)

    # Save search history if user is authenticated
    if current_user:
        search_history = SearchHistory(
            user_id=current_user.id,
            query=search.query,
            results_count=es_result["total"],
            search_time_ms=search_time_ms
        )
        db.add(search_history)
        db.commit()

    return result


@router.get("/history", response_model=list[SearchHistoryResponse])
async def get_search_history(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user)
):
    """Get user's search history"""
    if not current_user:
        return []

    history = (
        db.query(SearchHistory)
        .filter(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc())
        .limit(limit)
        .all()
    )

    return history
