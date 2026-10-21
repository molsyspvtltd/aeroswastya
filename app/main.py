"""
AeroHealth Sentinel - Main FastAPI Application
Government-grade cross-border traveler health monitoring platform
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from loguru import logger
import sys

from app.core.config import settings
from app.core.database import engine, Base
from app.core.redis_client import redis_client

# Import all routers
from app.routers import auth, icd10, checkpoint, wearable, admin, medical, questionnaire
from app.steg.steg_router import router as steg_router

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO" if not settings.DEBUG else "DEBUG"
)
logger.add(
    "logs/app.log",
    rotation="500 MB",
    retention="10 days",
    level="INFO"
)


# ============== LIFESPAN ==============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    Runs on startup and shutdown
    """
    # STARTUP
    logger.info("🚀 Starting AeroHealth Sentinel API...")

    # Initialize Redis
    await redis_client.connect()
    logger.info("✅ Redis connected")

    # Database connection test
    try:
        async with engine.begin() as conn:
            # Test connection
            await conn.run_sync(lambda _: None)
        logger.info("✅ Database connected")
    except Exception as e:
        logger.error(f"❌ Database connection failed: {str(e)}")

    logger.info(f"🌍 Environment: {settings.APP_ENV}")
    logger.info(f"🔐 CORS Origins: {settings.CORS_ORIGINS}")
    logger.info("✅ API is ready to accept requests")

    yield

    # SHUTDOWN
    logger.info("🛑 Shutting down AeroHealth Sentinel API...")
    await redis_client.disconnect()
    await engine.dispose()
    logger.info("✅ Cleanup complete")


# ============== APP INITIALIZATION ==============

app = FastAPI(
    title="AeroHealth Sentinel API",
    description="Cross-border traveler health monitoring with ML-powered risk assessment",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)


# ============== RATE LIMITING ==============

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ============== CORS ==============

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== REQUEST LOGGING MIDDLEWARE ==============

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    logger.info(f"📥 {request.method} {request.url.path} - Client: {request.client.host}")

    try:
        response = await call_next(request)
        logger.info(f"📤 {request.method} {request.url.path} - Status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"❌ {request.method} {request.url.path} - Error: {str(e)}")
        raise


# ============== AUDIT LOGGING MIDDLEWARE ==============

@app.middleware("http")
async def audit_log_middleware(request: Request, call_next):
    """
    Audit logging for sensitive operations
    (Production: would write to AuditLog table with hash chain)
    """
    response = await call_next(request)

    # Log mutations (POST, PUT, PATCH, DELETE)
    if request.method in ["POST", "PUT", "PATCH", "DELETE"]:
        action = f"{request.method}_{request.url.path.replace('/', '_').upper()}"
        logger.info(f"📋 AUDIT: {action} by {request.client.host}")

        # TODO: Write to AuditLog table with blockchain-style hash chain
        # from app.services.audit_service import AuditService
        # await audit_service.log_action(action, user_id, details)

    return response


# ============== EXCEPTION HANDLERS ==============

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"❌ Unhandled exception: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An internal server error occurred",
            "error": str(exc) if settings.DEBUG else "Internal server error"
        }
    )


# ============== ROUTES ==============

@app.get("/", tags=["Health Check"])
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def root(request: Request):
    """API health check"""
    return {
        "service": "AeroHealth Sentinel API",
        "version": "1.0.0",
        "status": "healthy",
        "environment": settings.APP_ENV
    }


@app.get("/health", tags=["Health Check"])
async def health_check():
    """Detailed health check"""
    # Check Redis
    try:
        redis_conn = await redis_client.get_client()
        await redis_conn.ping()
        redis_status = "healthy"
    except:
        redis_status = "unhealthy"

    # Check Database
    try:
        async with engine.begin() as conn:
            await conn.run_sync(lambda _: None)
        db_status = "healthy"
    except:
        db_status = "unhealthy"

    return {
        "status": "healthy" if redis_status == "healthy" and db_status == "healthy" else "degraded",
        "redis": redis_status,
        "database": db_status
    }


# ============== REGISTER ROUTERS ==============

API_V1_PREFIX = "/api/v1"

app.include_router(auth.router, prefix=API_V1_PREFIX)
app.include_router(icd10.router, prefix=API_V1_PREFIX)
app.include_router(checkpoint.router, prefix=API_V1_PREFIX)
app.include_router(wearable.router, prefix=API_V1_PREFIX)
app.include_router(admin.router, prefix=API_V1_PREFIX)
app.include_router(medical.router)  # Already has /api/v1/medical prefix
app.include_router(questionnaire.router)  # Already has /api/v1/questionnaire prefix

# Internal-only steganography router (NEVER expose publicly)
# In production: block /api/v1/internal/* at nginx/load balancer
app.include_router(steg_router, prefix=f"{API_V1_PREFIX}/internal")


# ============== STARTUP MESSAGE ==============

if __name__ == "__main__":
    import uvicorn

    logger.info("🚀 Starting development server...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
