"""
Tests for VM API endpoints.
"""
import pytest
from httpx import AsyncClient
from app.schemas.vm import VMStatus


class TestVMEndpoints:
    """Test class for VM API endpoints."""

    @pytest.mark.asyncio
    async def test_create_vm_success(self, client: AsyncClient, sample_vm_data):
        """Test successful VM creation."""
        response = await client.post("/api/v1/vms/", json=sample_vm_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_vm_data["name"]
        assert data["cpu_cores"] == sample_vm_data["cpu_cores"]
        assert data["ram_mb"] == sample_vm_data["ram_mb"]
        assert data["disk_gb"] == sample_vm_data["disk_gb"]
        assert data["status"] == VMStatus.STOPPED.value
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_create_vm_validation_error(self, client: AsyncClient, invalid_vm_data):
        """Test VM creation with invalid data."""
        response = await client.post("/api/v1/vms/", json=invalid_vm_data)

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_create_vm_duplicate_name(self, client: AsyncClient, sample_vm_data):
        """Test VM creation with duplicate name."""
        # Create first VM
        await client.post("/api/v1/vms/", json=sample_vm_data)

        # Try to create VM with same name
        response = await client.post("/api/v1/vms/", json=sample_vm_data)

        assert response.status_code == 400
        data = response.json()
        assert "already exists" in data["detail"]

    @pytest.mark.asyncio
    async def test_list_vms_empty(self, client: AsyncClient):
        """Test listing VMs when none exist."""
        response = await client.get("/api/v1/vms/")

        assert response.status_code == 200
        data = response.json()
        assert data["vms"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["size"] == 10

    @pytest.mark.asyncio
    async def test_list_vms_with_data(self, client: AsyncClient, sample_vm_data):
        """Test listing VMs with data."""
        # Create a VM first
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        response = await client.get("/api/v1/vms/")

        assert response.status_code == 200
        data = response.json()
        assert len(data["vms"]) == 1
        assert data["total"] == 1
        assert data["vms"][0]["id"] == created_vm["id"]

    @pytest.mark.asyncio
    async def test_list_vms_pagination(self, client: AsyncClient):
        """Test VM listing with pagination."""
        # Create multiple VMs
        for i in range(5):
            vm_data = {
                "name": f"test-vm-{i}",
                "cpu_cores": 2,
                "ram_mb": 4096,
                "disk_gb": 50
            }
            await client.post("/api/v1/vms/", json=vm_data)

        # Test pagination
        response = await client.get("/api/v1/vms/?skip=2&limit=2")

        assert response.status_code == 200
        data = response.json()
        assert len(data["vms"]) == 2
        assert data["total"] == 5
        assert data["page"] == 2
        assert data["size"] == 2

    @pytest.mark.asyncio
    async def test_get_vm_success(self, client: AsyncClient, sample_vm_data):
        """Test getting a VM by ID."""
        # Create a VM first
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        response = await client.get(f"/api/v1/vms/{created_vm['id']}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_vm["id"]
        assert data["name"] == sample_vm_data["name"]

    @pytest.mark.asyncio
    async def test_get_vm_not_found(self, client: AsyncClient):
        """Test getting a non-existent VM."""
        response = await client.get("/api/v1/vms/999")

        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]

    @pytest.mark.asyncio
    async def test_update_vm_success(self, client: AsyncClient, sample_vm_data):
        """Test updating a VM."""
        # Create a VM first
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        # Update the VM
        update_data = {"cpu_cores": 8, "ram_mb": 16384}
        response = await client.put(f"/api/v1/vms/{created_vm['id']}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["cpu_cores"] == 8
        assert data["ram_mb"] == 16384
        assert data["disk_gb"] == sample_vm_data["disk_gb"]  # Unchanged

    @pytest.mark.asyncio
    async def test_update_vm_not_found(self, client: AsyncClient):
        """Test updating a non-existent VM."""
        update_data = {"cpu_cores": 8}
        response = await client.put("/api/v1/vms/999", json=update_data)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_vm_success(self, client: AsyncClient, sample_vm_data):
        """Test deleting a stopped VM."""
        # Create a VM first
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        response = await client.delete(f"/api/v1/vms/{created_vm['id']}")

        assert response.status_code == 204

        # Verify VM is deleted
        get_response = await client.get(f"/api/v1/vms/{created_vm['id']}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_running_vm_fails(self, client: AsyncClient, sample_vm_data):
        """Test that deleting a running VM fails."""
        # Create and start a VM
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        await client.post(f"/api/v1/vms/{created_vm['id']}/start")

        response = await client.delete(f"/api/v1/vms/{created_vm['id']}")

        assert response.status_code == 400
        data = response.json()
        assert "Cannot delete" in data["detail"]

    @pytest.mark.asyncio
    async def test_start_vm_success(self, client: AsyncClient, sample_vm_data):
        """Test starting a stopped VM."""
        # Create a VM first
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        response = await client.post(f"/api/v1/vms/{created_vm['id']}/start")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == VMStatus.RUNNING.value

    @pytest.mark.asyncio
    async def test_start_running_vm_fails(self, client: AsyncClient, sample_vm_data):
        """Test that starting a running VM fails."""
        # Create and start a VM
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        await client.post(f"/api/v1/vms/{created_vm['id']}/start")

        # Try to start again
        response = await client.post(f"/api/v1/vms/{created_vm['id']}/start")

        assert response.status_code == 400
        data = response.json()
        assert "Cannot start" in data["detail"]

    @pytest.mark.asyncio
    async def test_stop_vm_success(self, client: AsyncClient, sample_vm_data):
        """Test stopping a running VM."""
        # Create and start a VM
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        await client.post(f"/api/v1/vms/{created_vm['id']}/start")

        response = await client.post(f"/api/v1/vms/{created_vm['id']}/stop")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == VMStatus.STOPPED.value

    @pytest.mark.asyncio
    async def test_stop_stopped_vm_fails(self, client: AsyncClient, sample_vm_data):
        """Test that stopping a stopped VM fails."""
        # Create a VM (it's stopped by default)
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        response = await client.post(f"/api/v1/vms/{created_vm['id']}/stop")

        assert response.status_code == 400
        data = response.json()
        assert "Cannot stop" in data["detail"]

    @pytest.mark.asyncio
    async def test_get_vm_status(self, client: AsyncClient, sample_vm_data):
        """Test getting VM status."""
        # Create a VM first
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        created_vm = create_response.json()

        response = await client.get(f"/api/v1/vms/{created_vm['id']}/status")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_vm["id"]
        assert data["status"] == VMStatus.STOPPED.value
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_vm_lifecycle(self, client: AsyncClient, sample_vm_data):
        """Test complete VM lifecycle: create -> start -> stop -> delete."""
        # Create VM
        create_response = await client.post("/api/v1/vms/", json=sample_vm_data)
        assert create_response.status_code == 201
        vm = create_response.json()

        # Start VM
        start_response = await client.post(f"/api/v1/vms/{vm['id']}/start")
        assert start_response.status_code == 200
        assert start_response.json()["status"] == VMStatus.RUNNING.value

        # Stop VM
        stop_response = await client.post(f"/api/v1/vms/{vm['id']}/stop")
        assert stop_response.status_code == 200
        assert stop_response.json()["status"] == VMStatus.STOPPED.value

        # Delete VM
        delete_response = await client.delete(f"/api/v1/vms/{vm['id']}")
        assert delete_response.status_code == 204

        # Verify deletion
        get_response = await client.get(f"/api/v1/vms/{vm['id']}")
        assert get_response.status_code == 404


class TestHealthEndpoints:
    """Test class for health check endpoints."""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: AsyncClient):
        """Test root endpoint."""
        response = await client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data

    @pytest.mark.asyncio
    async def test_health_endpoint(self, client: AsyncClient):
        """Test health check endpoint."""
        response = await client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
        assert "version" in data
