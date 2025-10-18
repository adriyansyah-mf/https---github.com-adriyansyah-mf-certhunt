from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_admin_user
from app.models import User
from sqlalchemy import func
from app.models import Certificate
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.redis_client import redis_client
from app.elasticsearch_client import es_client

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/health")
async def admin_health(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    # In a real app, add more checks (db ping, cache ping, etc.)
    total_certs = db.query(func.count(Certificate.id)).scalar() or 0
    total_users = db.query(func.count(User.id)).scalar() or 0
    return {
        "status": "ok",
        "db": True,
        "admin": current_admin.email,
        "totals": {"certificates": total_certs, "users": total_users},
    }


@router.get("/users")
async def list_users(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
    q: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    query = db.query(User)
    if q:
        like = f"%{q}%"
        query = query.filter((User.email.ilike(like)) | (User.username.ilike(like)))
    total = query.count()
    items = (
        query.order_by(User.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "results": [
            {
                "id": u.id,
                "email": u.email,
                "username": u.username,
                "is_active": u.is_active,
                "is_superuser": u.is_superuser,
                "created_at": u.created_at,
            }
            for u in items
        ],
    }


class UserUpdate(BaseModel):
    is_active: bool | None = None
    is_superuser: bool | None = None


@router.patch("/users/{user_id}")
async def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    changed = False
    if payload.is_active is not None and payload.is_active != user.is_active:
        user.is_active = payload.is_active
        changed = True
    if payload.is_superuser is not None and payload.is_superuser != user.is_superuser:
        user.is_superuser = payload.is_superuser
        changed = True
    if changed:
        db.add(user)
        db.commit()
        db.refresh(user)
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "is_active": user.is_active,
        "is_superuser": user.is_superuser,
    }


@router.get("/analytics")
async def analytics(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    total_users = db.query(func.count(User.id)).scalar() or 0
    new_users_week = (
        db.query(func.count(User.id))
        .filter(User.created_at >= week_ago)
        .scalar()
        or 0
    )
    total_certs = db.query(func.count(Certificate.id)).scalar() or 0
    certs_today = (
        db.query(func.count(Certificate.id))
        .filter(Certificate.created_at >= today)
        .scalar()
        or 0
    )
    certs_week = (
        db.query(func.count(Certificate.id))
        .filter(Certificate.created_at >= week_ago)
        .scalar()
        or 0
    )
    return {
        "users": {"total": total_users, "new_last_7d": new_users_week},
        "certificates": {
            "total": total_certs,
            "today": certs_today,
            "last_7d": certs_week,
        },
    }


@router.get("/ping")
async def ping(
    current_admin: User = Depends(get_current_admin_user)
):
    redis_ok = False
    es_ok = False
    try:
        if redis_client.redis:
            pong = await redis_client.redis.ping()
            redis_ok = bool(pong)
    except Exception:
        redis_ok = False
    try:
        if es_client.client:
            info = await es_client.client.info()
            es_ok = bool(info)
    except Exception:
        es_ok = False
    return {"redis": redis_ok, "elasticsearch": es_ok}


