"""
VM Manager API - Main FastAPI application.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.logging import setup_logging
from app.database import create_tables
from app.api.v1.router import api_router
from app.middleware.error_handler import ErrorHandlerMiddleware
from app.middleware.logging_middleware import LoggingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    setup_logging()
    await create_tables()
    yield
    # Shutdown
    pass


# Create FastAPI application
app = FastAPI(
    title=settings.project_name,
    description="""
    VM Manager API provides comprehensive virtual machine management capabilities.

    ## Features

    * **Create VMs** - Create new virtual machines with custom configurations
    * **Manage VMs** - Start, stop, and monitor VM status
    * **Update VMs** - Modify VM configurations
    * **List VMs** - Browse and search through all VMs
    * **Delete VMs** - Remove VMs that are no longer needed

    ## VM Configuration Limits

    * CPU Cores: 1-32
    * RAM: 512MB - 64GB
    * Disk: 10GB - 2TB

    ## VM States

    * **stopped** - VM is stopped and can be started or deleted
    * **running** - VM is running and can be stopped
    * **error** - VM is in error state and requires intervention
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(ErrorHandlerMiddleware)

# Include API routes
app.include_router(
    api_router,
    prefix=settings.api_v1_str
)


@app.get("/", tags=["Health"])
async def root():
    """
    Root endpoint for health check.
    """
    return {
        "message": "VM Manager API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    """
    return {
        "status": "healthy",
        "service": settings.project_name,
        "version": "1.0.0"
    }
