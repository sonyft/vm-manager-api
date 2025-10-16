"""
API v1 router configuration.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import vms

api_router = APIRouter()

# Include VM endpoints
api_router.include_router(
    vms.router,
    prefix="/vms",
    tags=["Virtual Machines"]
)
