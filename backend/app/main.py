from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import asyncio
from app.config import get_settings
from app.database import engine, Base, get_db
from app.redis_client import redis_client
from app.elasticsearch_client import es_client
from app.routers import auth, search, certificates, enrichment, admin
from app.services import start_enrichment_worker

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events - startup and shutdown"""
    # Startup
    logger.info("Starting CertHunt API...")

    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

    # Connect to Redis
    try:
        await redis_client.connect()
        logger.info("Connected to Redis")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")

    # Connect to Elasticsearch
    try:
        await es_client.connect()
        logger.info("Connected to Elasticsearch")
    except Exception as e:
        logger.error(f"Failed to connect to Elasticsearch: {e}")

    # Start background enrichment worker
    enrichment_task = None
    try:
        db = next(get_db())
        enrichment_task = asyncio.create_task(
            start_enrichment_worker(db, es_client=es_client, interval=60)
        )
        logger.info("Started domain enrichment background worker")
    except Exception as e:
        logger.error(f"Failed to start enrichment worker: {e}")

    yield

    # Shutdown
    logger.info("Shutting down CertHunt API...")
    if enrichment_task:
        enrichment_task.cancel()
        try:
            await enrichment_task
        except asyncio.CancelledError:
            logger.info("Enrichment worker cancelled")
    await redis_client.disconnect()
    await es_client.disconnect()


app = FastAPI(
    title="CertHunt API",
    description="Certificate Transparency Log Search Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=getattr(settings, "CORS_ORIGIN_REGEX", None),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(certificates.router, prefix="/api/v1")
app.include_router(enrichment.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "CertHunt API",
        "version": "1.0.0",
        "description": "Certificate Transparency Log Search Platform",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "redis": redis_client.redis is not None,
        "elasticsearch": es_client.client is not None
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
