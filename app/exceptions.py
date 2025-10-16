"""
Custom exceptions for the VM Manager API.
"""
from typing import Optional


class VMManagerException(Exception):
    """Base exception for VM Manager API."""

    def __init__(self, message: str, error_code: Optional[str] = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class VMNotFoundException(VMManagerException):
    """Raised when a VM is not found."""

    def __init__(self, vm_id: int):
        super().__init__(
            message=f"VM with ID {vm_id} not found",
            error_code="VM_NOT_FOUND"
        )


class VMAlreadyExistsException(VMManagerException):
    """Raised when trying to create a VM that already exists."""

    def __init__(self, name: str):
        super().__init__(
            message=f"VM with name '{name}' already exists",
            error_code="VM_ALREADY_EXISTS"
        )


class VMInvalidStateException(VMManagerException):
    """Raised when trying to perform an invalid state transition."""

    def __init__(self, vm_id: int, current_status: str, action: str):
        super().__init__(
            message=f"Cannot {action} VM {vm_id} in '{current_status}' state",
            error_code="VM_INVALID_STATE"
        )


class VMValidationException(VMManagerException):
    """Raised when VM data validation fails."""

    def __init__(self, message: str):
        super().__init__(
            message=f"VM validation error: {message}",
            error_code="VM_VALIDATION_ERROR"
        )


class DatabaseException(VMManagerException):
    """Raised when database operations fail."""

    def __init__(self, message: str):
        super().__init__(
            message=f"Database error: {message}",
            error_code="DATABASE_ERROR"
        )


class ResourceLimitException(VMManagerException):
    """Raised when resource limits are exceeded."""

    def __init__(self, resource: str, limit: int):
        super().__init__(
            message=f"Resource limit exceeded for {resource}: maximum {limit}",
            error_code="RESOURCE_LIMIT_EXCEEDED"
        )
