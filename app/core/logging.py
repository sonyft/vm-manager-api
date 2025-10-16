"""
Logging configuration for the VM Manager API.
"""
import sys
from loguru import logger
from app.config import settings


def setup_logging():
    """
    Configure logging for the application.
    """
    # Remove default handler
    logger.remove()

    # Add console handler with custom format
    logger.add(
        sys.stdout,
        level="INFO",
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level> | "
            "{extra}"
        ),
        serialize=False,
    )

    # Add file handler for production
    if not settings.debug:
        logger.add(
            "logs/vm_manager_{time:YYYY-MM-DD}.log",
            level="INFO",
            format=(
                "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
                "{level: <8} | "
                "{name}:{function}:{line} | "
                "{message} | "
                "{extra}"
            ),
            rotation="1 day",
            retention="30 days",
            compression="gz",
        )

    logger.info(f"Logging configured with level: {settings.log_level}")
