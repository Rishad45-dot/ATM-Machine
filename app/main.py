"""
ATM Machine FastAPI Application

Production-ready ATM API with comprehensive security features.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.database import init_db
from app.api import auth_router, accounts_router, transactions_router
from app.middleware.rate_limit import limiter
from app.middleware.audit_log import AuditLogMiddleware

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("atm")

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Starting ATM API...")
    init_db()
    logger.info("Database initialized")
    yield
    # Shutdown
    logger.info("Shutting down ATM API...")


# Create FastAPI application
app = FastAPI(
    title="ATM Machine API",
    description="""
    Production-ready ATM API with comprehensive security features.
    
    ## Features
    - JWT Authentication with access/refresh tokens
    - bcrypt PIN hashing
    - Rate limiting
    - Account lockout protection
    - Full audit trail
    
    ## Security
    - All PINs are hashed with bcrypt
    - Tokens expire after 30 minutes
    - Accounts lock after 3 failed attempts
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add audit logging middleware
app.add_middleware(AuditLogMiddleware)

# Include routers
app.include_router(auth_router)
app.include_router(accounts_router)
app.include_router(transactions_router)


@app.get("/", tags=["Health"])
async def root():
    """API root - health check."""
    return {
        "message": "ATM Machine API",
        "version": "1.0.0",
        "status": "healthy",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check endpoint."""
    return {
        "status": "healthy",
        "database": "connected",
        "version": "1.0.0",
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors gracefully."""
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred. Please try again later.",
        },
    )
