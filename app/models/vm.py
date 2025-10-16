"""
SQLAlchemy model for Virtual Machine.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, CheckConstraint
from sqlalchemy.sql import func

from app.database import Base


class VM(Base):
    """
    Virtual Machine model.

    Represents a virtual machine with its configuration and state.
    """
    __tablename__ = "vms"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)

    # VM Configuration
    name = Column(
        String(100), 
        nullable=False, 
        unique=True, 
        index=True,
        comment="Unique name for the virtual machine"
    )
    cpu_cores = Column(
        Integer, 
        nullable=False,
        comment="Number of CPU cores allocated to the VM"
    )
    ram_mb = Column(
        Integer, 
        nullable=False,
        comment="RAM allocated to the VM in megabytes"
    )
    disk_gb = Column(
        Integer, 
        nullable=False,
        comment="Disk space allocated to the VM in gigabytes"
    )

    # VM State
    status = Column(
        String(20), 
        nullable=False, 
        default="stopped",
        comment="Current status of the VM (running, stopped, error)"
    )

    # Timestamps
    created_at = Column(
        DateTime(timezone=True), 
        nullable=False, 
        server_default=func.now(),
        comment="Timestamp when the VM was created"
    )
    updated_at = Column(
        DateTime(timezone=True), 
        nullable=False, 
        server_default=func.now(),
        onupdate=func.now(),
        comment="Timestamp when the VM was last updated"
    )

    # Database constraints for data validation
    __table_args__ = (
        CheckConstraint('cpu_cores >= 1 AND cpu_cores <= 32', name='valid_cpu_cores'),
        CheckConstraint('ram_mb >= 512 AND ram_mb <= 65536', name='valid_ram_mb'),
        CheckConstraint('disk_gb >= 10 AND disk_gb <= 2048', name='valid_disk_gb'),
        CheckConstraint(
            "status IN ('running', 'stopped', 'error')", 
            name='valid_status'
        ),
        CheckConstraint('LENGTH(name) >= 3', name='name_min_length'),
    )

    def __repr__(self) -> str:
        return f"<VM(id={self.id}, name='{self.name}', status='{self.status}')>"

    def to_dict(self) -> dict:
        """Convert model instance to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "cpu_cores": self.cpu_cores,
            "ram_mb": self.ram_mb,
            "disk_gb": self.disk_gb,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
