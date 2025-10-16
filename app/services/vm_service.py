"""
Business logic service for VM operations.
"""
import asyncio
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from loguru import logger

from app.models.vm import VM
from app.schemas.vm import VMCreate, VMUpdate, VMStatus
from app.exceptions import (
    VMNotFoundException,
    VMAlreadyExistsException,
    VMInvalidStateException,
    DatabaseException,
)


class VMService:
    """Service class for VM business logic operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_vm(self, vm_data: VMCreate) -> VM:
        """
        Create a new virtual machine.

        Args:
            vm_data: VM creation data

        Returns:
            VM: Created VM instance

        Raises:
            VMAlreadyExistsException: If VM with same name already exists
            DatabaseException: If database operation fails
        """
        try:
            # Check if VM with same name already exists
            existing_vm = await self.get_vm_by_name(vm_data.name)
            if existing_vm:
                raise VMAlreadyExistsException(vm_data.name)

            # Create new VM instance
            db_vm = VM(
                name=vm_data.name,
                cpu_cores=vm_data.cpu_cores,
                ram_mb=vm_data.ram_mb,
                disk_gb=vm_data.disk_gb,
                status=VMStatus.STOPPED.value
            )

            self.db.add(db_vm)
            await self.db.commit()
            await self.db.refresh(db_vm)

            logger.info(f"Created VM: {db_vm.name} (ID: {db_vm.id})")
            return db_vm

        except IntegrityError as e:
            await self.db.rollback()
            logger.error(f"Integrity error creating VM: {e}")
            raise VMAlreadyExistsException(vm_data.name)
        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(f"Database error creating VM: {e}")
            raise DatabaseException(str(e))

    async def get_vm(self, vm_id: int) -> VM:
        """
        Get a VM by ID.

        Args:
            vm_id: VM identifier

        Returns:
            VM: VM instance

        Raises:
            VMNotFoundException: If VM is not found
        """
        try:
            result = await self.db.execute(select(VM).where(VM.id == vm_id))
            vm = result.scalar_one_or_none()

            if not vm:
                raise VMNotFoundException(vm_id)

            return vm

        except SQLAlchemyError as e:
            logger.error(f"Database error getting VM {vm_id}: {e}")
            raise DatabaseException(str(e))

    async def get_vm_by_name(self, name: str) -> Optional[VM]:
        """
        Get a VM by name.

        Args:
            name: VM name

        Returns:
            VM or None: VM instance if found, None otherwise
        """
        try:
            result = await self.db.execute(select(VM).where(VM.name == name))
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Database error getting VM by name {name}: {e}")
            raise DatabaseException(str(e))

    async def list_vms(self, skip: int = 0, limit: int = 100) -> List[VM]:
        """
        List all VMs with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List[VM]: List of VM instances
        """
        try:
            result = await self.db.execute(
                select(VM).offset(skip).limit(limit).order_by(VM.created_at.desc())
            )
            return result.scalars().all()
        except SQLAlchemyError as e:
            logger.error(f"Database error listing VMs: {e}")
            raise DatabaseException(str(e))

    async def update_vm(self, vm_id: int, vm_data: VMUpdate) -> VM:
        """
        Update a VM configuration.

        Args:
            vm_id: VM identifier
            vm_data: VM update data

        Returns:
            VM: Updated VM instance

        Raises:
            VMNotFoundException: If VM is not found
            VMAlreadyExistsException: If new name conflicts with existing VM
            DatabaseException: If database operation fails
        """
        try:
            # Get existing VM
            vm = await self.get_vm(vm_id)

            # Check if new name conflicts with existing VM
            if vm_data.name and vm_data.name != vm.name:
                existing_vm = await self.get_vm_by_name(vm_data.name)
                if existing_vm:
                    raise VMAlreadyExistsException(vm_data.name)

            # Update fields
            update_data = vm_data.dict(exclude_unset=True)
            if update_data:
                await self.db.execute(
                    update(VM)
                    .where(VM.id == vm_id)
                    .values(**update_data)
                )
                await self.db.commit()
                await self.db.refresh(vm)

            logger.info(f"Updated VM: {vm.name} (ID: {vm.id})")
            return vm

        except IntegrityError as e:
            await self.db.rollback()
            logger.error(f"Integrity error updating VM {vm_id}: {e}")
            if "unique constraint" in str(e).lower():
                raise VMAlreadyExistsException(vm_data.name or "unknown")
            raise DatabaseException(str(e))
        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(f"Database error updating VM {vm_id}: {e}")
            raise DatabaseException(str(e))

    async def delete_vm(self, vm_id: int) -> bool:
        """
        Delete a VM.

        Args:
            vm_id: VM identifier

        Returns:
            bool: True if VM was deleted

        Raises:
            VMNotFoundException: If VM is not found
            VMInvalidStateException: If VM is running
            DatabaseException: If database operation fails
        """
        try:
            vm = await self.get_vm(vm_id)

            # Cannot delete running VM
            if vm.status == VMStatus.RUNNING.value:
                raise VMInvalidStateException(vm_id, vm.status, "delete")

            await self.db.delete(vm)
            await self.db.commit()

            logger.info(f"Deleted VM: {vm.name} (ID: {vm.id})")
            return True

        except SQLAlchemyError as e:
            await self.db.rollback()
            logger.error(f"Database error deleting VM {vm_id}: {e}")
            raise DatabaseException(str(e))

    async def start_vm(self, vm_id: int) -> VM:
        """
        Start a VM.

        Args:
            vm_id: VM identifier

        Returns:
            VM: Updated VM instance

        Raises:
            VMNotFoundException: If VM is not found
            VMInvalidStateException: If VM is already running or in error state
        """
        vm = await self.get_vm(vm_id)

        if vm.status == VMStatus.RUNNING.value:
            raise VMInvalidStateException(vm_id, vm.status, "start")
        elif vm.status == VMStatus.ERROR.value:
            raise VMInvalidStateException(vm_id, vm.status, "start")

        # Simulate VM startup time
        await asyncio.sleep(0.1)

        # Update status
        await self.db.execute(
            update(VM)
            .where(VM.id == vm_id)
            .values(status=VMStatus.RUNNING.value)
        )
        await self.db.commit()
        await self.db.refresh(vm)

        logger.info(f"Started VM: {vm.name} (ID: {vm.id})")
        return vm

    async def stop_vm(self, vm_id: int) -> VM:
        """
        Stop a VM.

        Args:
            vm_id: VM identifier

        Returns:
            VM: Updated VM instance

        Raises:
            VMNotFoundException: If VM is not found
            VMInvalidStateException: If VM is already stopped
        """
        vm = await self.get_vm(vm_id)

        if vm.status == VMStatus.STOPPED.value:
            raise VMInvalidStateException(vm_id, vm.status, "stop")

        # Simulate VM shutdown time
        await asyncio.sleep(0.1)

        # Update status
        await self.db.execute(
            update(VM)
            .where(VM.id == vm_id)
            .values(status=VMStatus.STOPPED.value)
        )
        await self.db.commit()
        await self.db.refresh(vm)

        logger.info(f"Stopped VM: {vm.name} (ID: {vm.id})")
        return vm

    async def get_vm_status(self, vm_id: int) -> VM:
        """
        Get VM status.

        Args:
            vm_id: VM identifier

        Returns:
            VM: VM instance with current status
        """
        return await self.get_vm(vm_id)

    async def count_vms(self) -> int:
        """
        Count total number of VMs.

        Returns:
            int: Total VM count
        """
        try:
            result = await self.db.execute(select(VM.id))
            return len(result.scalars().all())
        except SQLAlchemyError as e:
            logger.error(f"Database error counting VMs: {e}")
            raise DatabaseException(str(e))
