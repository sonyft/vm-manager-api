"""
Pydantic schemas for VM request/response validation.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, validator
from enum import Enum

from app.config import settings


class VMStatus(str, Enum):
    """Valid VM status values."""
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"


class VMBase(BaseModel):
    """Base VM schema with common fields."""
    name: str = Field(
        ..., 
        min_length=3, 
        max_length=100,
        description="Unique name for the virtual machine",
        example="web-server-01"
    )
    cpu_cores: int = Field(
        ..., 
        ge=settings.min_cpu_cores, 
        le=settings.max_cpu_cores,
        description="Number of CPU cores (1-32)",
        example=4
    )
    ram_mb: int = Field(
        ..., 
        ge=settings.min_ram_mb, 
        le=settings.max_ram_mb,
        description="RAM in megabytes (512-65536)",
        example=8192
    )
    disk_gb: int = Field(
        ..., 
        ge=settings.min_disk_gb, 
        le=settings.max_disk_gb,
        description="Disk space in gigabytes (10-2048)",
        example=100
    )

    @validator('name')
    def validate_name(cls, v):
        """Validate VM name format."""
        if not v.replace('-', '').replace('_', '').isalnum():
            raise ValueError('Name must contain only alphanumeric characters, hyphens, and underscores')
        return v.lower()  # Convert to lowercase for consistency


class VMCreate(VMBase):
    """Schema for creating a new VM."""
    pass


class VMUpdate(BaseModel):
    """Schema for updating an existing VM."""
    name: Optional[str] = Field(
        None, 
        min_length=3, 
        max_length=100,
        description="Unique name for the virtual machine"
    )
    cpu_cores: Optional[int] = Field(
        None, 
        ge=settings.min_cpu_cores, 
        le=settings.max_cpu_cores,
        description="Number of CPU cores (1-32)"
    )
    ram_mb: Optional[int] = Field(
        None, 
        ge=settings.min_ram_mb, 
        le=settings.max_ram_mb,
        description="RAM in megabytes (512-65536)"
    )
    disk_gb: Optional[int] = Field(
        None, 
        ge=settings.min_disk_gb, 
        le=settings.max_disk_gb,
        description="Disk space in gigabytes (10-2048)"
    )

    @validator('name')
    def validate_name(cls, v):
        """Validate VM name format."""
        if v is not None:
            if not v.replace('-', '').replace('_', '').isalnum():
                raise ValueError('Name must contain only alphanumeric characters, hyphens, and underscores')
            return v.lower()
        return v


class VMResponse(VMBase):
    """Schema for VM response."""
    id: int = Field(..., description="Unique identifier for the VM")
    status: VMStatus = Field(..., description="Current status of the VM")
    created_at: datetime = Field(..., description="Timestamp when the VM was created")
    updated_at: datetime = Field(..., description="Timestamp when the VM was last updated")

    class Config:
        from_attributes = True  # Enable ORM mode for SQLAlchemy models


class VMStatusResponse(BaseModel):
    """Schema for VM status response."""
    id: int = Field(..., description="Unique identifier for the VM")
    status: VMStatus = Field(..., description="Current status of the VM")
    updated_at: datetime = Field(..., description="Timestamp when the status was last updated")

    class Config:
        from_attributes = True


class VMListResponse(BaseModel):
    """Schema for VM list response."""
    vms: list[VMResponse] = Field(..., description="List of virtual machines")
    total: int = Field(..., description="Total number of VMs")
    page: int = Field(default=1, description="Current page number")
    size: int = Field(default=10, description="Number of items per page")


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code for programmatic handling")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")
