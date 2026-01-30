from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.core.logger import logger
from app.core.database import Database
from app.api import sites, scenarios, tests
from app.services.scheduler import scheduler_service
from app.models.schemas import HealthResponse

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("🚀 Starting Smoke Test Automation API")
    logger.info(f"Environment: {settings.environment}")
    
    # Initialize database
    Database.get_client()
    
    # Start scheduler if enabled
    await scheduler_service.start()
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down Smoke Test Automation API")
    await scheduler_service.stop()


# Create FastAPI app
app = FastAPI(
    title="Smoke Test Automation",
    description="Automated smoke testing for e-commerce websites",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(sites.router, prefix="/api")
app.include_router(scenarios.router, prefix="/api")
app.include_router(tests.router, prefix="/api")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "message": "Smoke Test Automation API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    db_healthy = await Database.health_check()
    
    return HealthResponse(
        status="healthy" if db_healthy else "unhealthy",
        database=db_healthy,
        version="1.0.0"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development"
    )
