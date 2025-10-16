"""
VM management API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.vm_service import VMService
from app.schemas.vm import (
    VMCreate, 
    VMUpdate, 
    VMResponse, 
    VMStatusResponse, 
    VMListResponse,
    ErrorResponse
)
from app.exceptions import (
    VMNotFoundException,
    VMAlreadyExistsException,
    VMInvalidStateException,
    VMManagerException
)

router = APIRouter()


def get_vm_service(db: AsyncSession = Depends(get_db)) -> VMService:
    """Dependency to get VM service instance."""
    return VMService(db)


@router.post(
    "/",
    response_model=VMResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new virtual machine",
    description="Create a new virtual machine with specified configuration.",
    responses={
        201: {"description": "VM created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data or VM already exists"},
        422: {"description": "Validation error"},
    }
)
async def create_vm(
    vm_data: VMCreate,
    vm_service: VMService = Depends(get_vm_service)
) -> VMResponse:
    """
    Create a new virtual machine.

    - **name**: Unique name for the VM (3-100 characters, alphanumeric with hyphens/underscores)
    - **cpu_cores**: Number of CPU cores (1-32)
    - **ram_mb**: RAM in megabytes (512-65536)
    - **disk_gb**: Disk space in gigabytes (10-2048)
    """
    try:
        vm = await vm_service.create_vm(vm_data)
        return VMResponse.from_orm(vm)
    except VMAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message
        )


@router.get(
    "/",
    response_model=VMListResponse,
    summary="List all virtual machines",
    description="Retrieve a paginated list of all virtual machines.",
    responses={
        200: {"description": "List of VMs retrieved successfully"},
        422: {"description": "Invalid query parameters"},
    }
)
async def list_vms(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    vm_service: VMService = Depends(get_vm_service)
) -> VMListResponse:
    """
    List all virtual machines with pagination.

    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (1-100, default: 10)
    """
    vms = await vm_service.list_vms(skip=skip, limit=limit)
    total = await vm_service.count_vms()

    return VMListResponse(
        vms=[VMResponse.from_orm(vm) for vm in vms],
        total=total,
        page=(skip // limit) + 1,
        size=limit
    )


@router.get(
    "/{vm_id}",
    response_model=VMResponse,
    summary="Get virtual machine details",
    description="Retrieve detailed information about a specific virtual machine.",
    responses={
        200: {"description": "VM details retrieved successfully"},
        404: {"model": ErrorResponse, "description": "VM not found"},
    }
)
async def get_vm(
    vm_id: int,
    vm_service: VMService = Depends(get_vm_service)
) -> VMResponse:
    """
    Get detailed information about a virtual machine.

    - **vm_id**: Unique identifier of the VM
    """
    try:
        vm = await vm_service.get_vm(vm_id)
        return VMResponse.from_orm(vm)
    except VMNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )


@router.put(
    "/{vm_id}",
    response_model=VMResponse,
    summary="Update virtual machine configuration",
    description="Update the configuration of an existing virtual machine.",
    responses={
        200: {"description": "VM updated successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data or name conflict"},
        404: {"model": ErrorResponse, "description": "VM not found"},
        422: {"description": "Validation error"},
    }
)
async def update_vm(
    vm_id: int,
    vm_data: VMUpdate,
    vm_service: VMService = Depends(get_vm_service)
) -> VMResponse:
    """
    Update the configuration of a virtual machine.

    - **vm_id**: Unique identifier of the VM
    - All fields are optional and only provided fields will be updated
    """
    try:
        vm = await vm_service.update_vm(vm_id, vm_data)
        return VMResponse.from_orm(vm)
    except VMNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
    except VMAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message
        )


@router.delete(
    "/{vm_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete virtual machine",
    description="Delete a virtual machine. VM must be stopped before deletion.",
    responses={
        204: {"description": "VM deleted successfully"},
        400: {"model": ErrorResponse, "description": "VM is running and cannot be deleted"},
        404: {"model": ErrorResponse, "description": "VM not found"},
    }
)
async def delete_vm(
    vm_id: int,
    vm_service: VMService = Depends(get_vm_service)
):
    """
    Delete a virtual machine.

    - **vm_id**: Unique identifier of the VM
    - VM must be in 'stopped' state to be deleted
    """
    try:
        await vm_service.delete_vm(vm_id)
    except VMNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
    except VMInvalidStateException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message
        )


@router.post(
    "/{vm_id}/start",
    response_model=VMStatusResponse,
    summary="Start virtual machine",
    description="Start a stopped virtual machine.",
    responses={
        200: {"description": "VM started successfully"},
        400: {"model": ErrorResponse, "description": "VM is already running or in error state"},
        404: {"model": ErrorResponse, "description": "VM not found"},
    }
)
async def start_vm(
    vm_id: int,
    vm_service: VMService = Depends(get_vm_service)
) -> VMStatusResponse:
    """
    Start a virtual machine.

    - **vm_id**: Unique identifier of the VM
    - VM must be in 'stopped' state to be started
    """
    try:
        vm = await vm_service.start_vm(vm_id)
        return VMStatusResponse.from_orm(vm)
    except VMNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
    except VMInvalidStateException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message
        )


@router.post(
    "/{vm_id}/stop",
    response_model=VMStatusResponse,
    summary="Stop virtual machine",
    description="Stop a running virtual machine.",
    responses={
        200: {"description": "VM stopped successfully"},
        400: {"model": ErrorResponse, "description": "VM is already stopped"},
        404: {"model": ErrorResponse, "description": "VM not found"},
    }
)
async def stop_vm(
    vm_id: int,
    vm_service: VMService = Depends(get_vm_service)
) -> VMStatusResponse:
    """
    Stop a virtual machine.

    - **vm_id**: Unique identifier of the VM
    - VM must be in 'running' state to be stopped
    """
    try:
        vm = await vm_service.stop_vm(vm_id)
        return VMStatusResponse.from_orm(vm)
    except VMNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
    except VMInvalidStateException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message
        )


@router.get(
    "/{vm_id}/status",
    response_model=VMStatusResponse,
    summary="Get virtual machine status",
    description="Get the current status of a virtual machine.",
    responses={
        200: {"description": "VM status retrieved successfully"},
        404: {"model": ErrorResponse, "description": "VM not found"},
    }
)
async def get_vm_status(
    vm_id: int,
    vm_service: VMService = Depends(get_vm_service)
) -> VMStatusResponse:
    """
    Get the current status of a virtual machine.

    - **vm_id**: Unique identifier of the VM
    """
    try:
        vm = await vm_service.get_vm_status(vm_id)
        return VMStatusResponse.from_orm(vm)
    except VMNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
