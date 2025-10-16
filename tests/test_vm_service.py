"""
Tests for VM service layer.
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.vm_service import VMService
from app.schemas.vm import VMCreate, VMUpdate, VMStatus
from app.exceptions import (
    VMNotFoundException,
    VMAlreadyExistsException,
    VMInvalidStateException
)
from tests.fixtures.vm_fixtures import *


class TestVMService:
    """Test class for VM service operations."""

    @pytest.mark.asyncio
    async def test_create_vm_success(self, db_session: AsyncSession):
        """Test successful VM creation."""
        service = VMService(db_session)
        vm_data = VMCreate(
            name="test-vm",
            cpu_cores=4,
            ram_mb=8192,
            disk_gb=100
        )

        vm = await service.create_vm(vm_data)

        assert vm.id is not None
        assert vm.name == "test-vm"
        assert vm.cpu_cores == 4
        assert vm.ram_mb == 8192
        assert vm.disk_gb == 100
        assert vm.status == VMStatus.STOPPED.value
        assert vm.created_at is not None
        assert vm.updated_at is not None

    @pytest.mark.asyncio
    async def test_create_vm_duplicate_name(self, db_session: AsyncSession, vm_factory):
        """Test VM creation with duplicate name."""
        # Create a VM first
        await vm_factory(name="test-vm")

        service = VMService(db_session)
        vm_data = VMCreate(
            name="test-vm",
            cpu_cores=4,
            ram_mb=8192,
            disk_gb=100
        )

        with pytest.raises(VMAlreadyExistsException):
            await service.create_vm(vm_data)

    @pytest.mark.asyncio
    async def test_get_vm_success(self, db_session: AsyncSession, vm_factory):
        """Test getting a VM by ID."""
        # Create a VM first
        created_vm = await vm_factory()

        service = VMService(db_session)
        vm = await service.get_vm(created_vm.id)

        assert vm.id == created_vm.id
        assert vm.name == created_vm.name

    @pytest.mark.asyncio
    async def test_get_vm_not_found(self, db_session: AsyncSession):
        """Test getting a non-existent VM."""
        service = VMService(db_session)

        with pytest.raises(VMNotFoundException):
            await service.get_vm(999)

    @pytest.mark.asyncio
    async def test_get_vm_by_name_success(self, db_session: AsyncSession, vm_factory):
        """Test getting a VM by name."""
        # Create a VM first
        created_vm = await vm_factory(name="unique-vm")

        service = VMService(db_session)
        vm = await service.get_vm_by_name("unique-vm")

        assert vm is not None
        assert vm.id == created_vm.id
        assert vm.name == "unique-vm"

    @pytest.mark.asyncio
    async def test_get_vm_by_name_not_found(self, db_session: AsyncSession):
        """Test getting a non-existent VM by name."""
        service = VMService(db_session)
        vm = await service.get_vm_by_name("non-existent")

        assert vm is None

    @pytest.mark.asyncio
    async def test_list_vms_empty(self, db_session: AsyncSession):
        """Test listing VMs when none exist."""
        service = VMService(db_session)
        vms = await service.list_vms()

        assert vms == []

    @pytest.mark.asyncio
    async def test_list_vms_with_data(self, db_session: AsyncSession, multiple_vms_factory):
        """Test listing VMs with data."""
        # Create multiple VMs
        created_vms = await multiple_vms_factory(3)

        service = VMService(db_session)
        vms = await service.list_vms()

        assert len(vms) == 3
        # VMs should be ordered by created_at desc
        assert vms[0].id == created_vms[2].id  # Most recent first

    @pytest.mark.asyncio
    async def test_list_vms_pagination(self, db_session: AsyncSession, multiple_vms_factory):
        """Test VM listing with pagination."""
        # Create multiple VMs
        await multiple_vms_factory(5)

        service = VMService(db_session)
        vms = await service.list_vms(skip=2, limit=2)

        assert len(vms) == 2

    @pytest.mark.asyncio
    async def test_update_vm_success(self, db_session: AsyncSession, vm_factory):
        """Test updating a VM."""
        # Create a VM first
        created_vm = await vm_factory()

        service = VMService(db_session)
        update_data = VMUpdate(cpu_cores=8, ram_mb=16384)

        updated_vm = await service.update_vm(created_vm.id, update_data)

        assert updated_vm.id == created_vm.id
        assert updated_vm.cpu_cores == 8
        assert updated_vm.ram_mb == 16384
        assert updated_vm.disk_gb == created_vm.disk_gb  # Unchanged

    @pytest.mark.asyncio
    async def test_update_vm_name_conflict(self, db_session: AsyncSession, vm_factory):
        """Test updating VM with conflicting name."""
        # Create two VMs
        vm1 = await vm_factory(name="vm-1")
        vm2 = await vm_factory(name="vm-2")

        service = VMService(db_session)
        update_data = VMUpdate(name="vm-1")  # Try to use existing name

        with pytest.raises(VMAlreadyExistsException):
            await service.update_vm(vm2.id, update_data)

    @pytest.mark.asyncio
    async def test_update_vm_not_found(self, db_session: AsyncSession):
        """Test updating a non-existent VM."""
        service = VMService(db_session)
        update_data = VMUpdate(cpu_cores=8)

        with pytest.raises(VMNotFoundException):
            await service.update_vm(999, update_data)

    @pytest.mark.asyncio
    async def test_delete_vm_success(self, db_session: AsyncSession, vm_factory):
        """Test deleting a stopped VM."""
        # Create a VM first
        created_vm = await vm_factory()

        service = VMService(db_session)
        result = await service.delete_vm(created_vm.id)

        assert result is True

        # Verify VM is deleted
        with pytest.raises(VMNotFoundException):
            await service.get_vm(created_vm.id)

    @pytest.mark.asyncio
    async def test_delete_running_vm_fails(self, db_session: AsyncSession, running_vm_factory):
        """Test that deleting a running VM fails."""
        # Create a running VM
        running_vm = await running_vm_factory()

        service = VMService(db_session)

        with pytest.raises(VMInvalidStateException):
            await service.delete_vm(running_vm.id)

    @pytest.mark.asyncio
    async def test_delete_vm_not_found(self, db_session: AsyncSession):
        """Test deleting a non-existent VM."""
        service = VMService(db_session)

        with pytest.raises(VMNotFoundException):
            await service.delete_vm(999)

    @pytest.mark.asyncio
    async def test_start_vm_success(self, db_session: AsyncSession, vm_factory):
        """Test starting a stopped VM."""
        # Create a stopped VM
        created_vm = await vm_factory()

        service = VMService(db_session)
        started_vm = await service.start_vm(created_vm.id)

        assert started_vm.status == VMStatus.RUNNING.value

    @pytest.mark.asyncio
    async def test_start_running_vm_fails(self, db_session: AsyncSession, running_vm_factory):
        """Test that starting a running VM fails."""
        # Create a running VM
        running_vm = await running_vm_factory()

        service = VMService(db_session)

        with pytest.raises(VMInvalidStateException):
            await service.start_vm(running_vm.id)

    @pytest.mark.asyncio
    async def test_start_vm_not_found(self, db_session: AsyncSession):
        """Test starting a non-existent VM."""
        service = VMService(db_session)

        with pytest.raises(VMNotFoundException):
            await service.start_vm(999)

    @pytest.mark.asyncio
    async def test_stop_vm_success(self, db_session: AsyncSession, running_vm_factory):
        """Test stopping a running VM."""
        # Create a running VM
        running_vm = await running_vm_factory()

        service = VMService(db_session)
        stopped_vm = await service.stop_vm(running_vm.id)

        assert stopped_vm.status == VMStatus.STOPPED.value

    @pytest.mark.asyncio
    async def test_stop_stopped_vm_fails(self, db_session: AsyncSession, vm_factory):
        """Test that stopping a stopped VM fails."""
        # Create a stopped VM
        stopped_vm = await vm_factory()

        service = VMService(db_session)

        with pytest.raises(VMInvalidStateException):
            await service.stop_vm(stopped_vm.id)

    @pytest.mark.asyncio
    async def test_stop_vm_not_found(self, db_session: AsyncSession):
        """Test stopping a non-existent VM."""
        service = VMService(db_session)

        with pytest.raises(VMNotFoundException):
            await service.stop_vm(999)

    @pytest.mark.asyncio
    async def test_get_vm_status(self, db_session: AsyncSession, vm_factory):
        """Test getting VM status."""
        # Create a VM
        created_vm = await vm_factory()

        service = VMService(db_session)
        vm = await service.get_vm_status(created_vm.id)

        assert vm.id == created_vm.id
        assert vm.status == VMStatus.STOPPED.value

    @pytest.mark.asyncio
    async def test_count_vms(self, db_session: AsyncSession, multiple_vms_factory):
        """Test counting VMs."""
        # Initially no VMs
        service = VMService(db_session)
        count = await service.count_vms()
        assert count == 0

        # Create multiple VMs
        await multiple_vms_factory(3)

        count = await service.count_vms()
        assert count == 3
