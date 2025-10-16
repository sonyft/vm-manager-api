"""
Application configuration using Pydantic Settings.
"""
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/vm_manager",
        description="Database connection URL"
    )
    test_database_url: str = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/vm_manager_test",
        description="Test database connection URL"
    )

    # Application
    debug: bool = Field(default=False, description="Debug mode")
    secret_key: str = Field(default="dev-secret-key", description="Secret key for JWT")
    api_v1_str: str = Field(default="/api/v1", description="API v1 prefix")
    project_name: str = Field(default="VM Manager API", description="Project name")

    # Server
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")

    # VM Configuration Limits
    max_cpu_cores: int = Field(default=32, description="Maximum CPU cores per VM")
    min_cpu_cores: int = Field(default=1, description="Minimum CPU cores per VM")
    max_ram_mb: int = Field(default=65536, description="Maximum RAM in MB per VM")  # 64GB
    min_ram_mb: int = Field(default=512, description="Minimum RAM in MB per VM")
    max_disk_gb: int = Field(default=2048, description="Maximum disk size in GB per VM")  # 2TB
    min_disk_gb: int = Field(default=10, description="Minimum disk size in GB per VM")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
