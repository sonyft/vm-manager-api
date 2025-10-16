"""
VM-specific test fixtures.
"""
import pytest
from app.models.vm import VM
from app.schemas.vm import VMStatus


@pytest.fixture
def vm_factory(db_session):
    """Factory for creating VM instances."""

    async def _create_vm(
        name: str = "test-vm",
        cpu_cores: int = 4,
        ram_mb: int = 8192,
        disk_gb: int = 100,
        status: str = VMStatus.STOPPED.value
    ) -> VM:
        vm = VM(
            name=name,
            cpu_cores=cpu_cores,
            ram_mb=ram_mb,
            disk_gb=disk_gb,
            status=status
        )
        db_session.add(vm)
        await db_session.commit()
        await db_session.refresh(vm)
        return vm

    return _create_vm


@pytest.fixture
def running_vm_factory(vm_factory):
    """Factory for creating running VM instances."""

    async def _create_running_vm(**kwargs):
        kwargs.setdefault("status", VMStatus.RUNNING.value)
        return await vm_factory(**kwargs)

    return _create_running_vm


@pytest.fixture
def multiple_vms_factory(vm_factory):
    """Factory for creating multiple VM instances."""

    async def _create_multiple_vms(count: int = 3):
        vms = []
        for i in range(count):
            vm = await vm_factory(
                name=f"test-vm-{i}",
                cpu_cores=2 + i,
                ram_mb=4096 * (i + 1),
                disk_gb=50 * (i + 1)
            )
            vms.append(vm)
        return vms

    return _create_multiple_vms
