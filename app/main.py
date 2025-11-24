"""
FastAPI application entry point
CMS Service for creator storefronts
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db, close_db
from app.routes import content_router, site_router
from app.utils import logger
from app.config import settings


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("=" * 50)
    logger.info("Starting CMS Service Application")
    logger.info("=" * 50)

    try:
        # Initialize database
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("=" * 50)
    logger.info("Shutting down CMS Service Application")
    logger.info("=" * 50)

    try:
        # Close database connections
        await close_db()
        logger.info("Database connections closed successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}")

    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="CMS Service API",
    description="Minimal CMS backend for creator storefronts with versioning support",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(site_router)
app.include_router(content_router)


@app.get("/", tags=["Health"])
async def root():
    """
    Root endpoint - API health check
    """
    logger.debug("Health check endpoint called")
    return {
        "status": "healthy",
        "service": "CMS Service API",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint
    """
    logger.debug("Health check endpoint called")
    return {
        "status": "healthy",
        "database": "connected"
    }


if __name__ == "__main__":
    import uvicorn

    logger.info("Starting uvicorn server...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
