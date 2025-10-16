"""
Error handling middleware for the VM Manager API.
"""
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger
from datetime import datetime
import traceback

from app.exceptions import VMManagerException


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle all exceptions in a centralized way.
    """

    async def dispatch(self, request: Request, call_next):
        """
        Process the request and handle any exceptions.

        Args:
            request: The incoming request
            call_next: The next middleware or endpoint

        Returns:
            Response: JSON response with error details
        """
        try:
            response = await call_next(request)
            return response

        except VMManagerException as exc:
            # Handle custom application exceptions
            logger.warning(
                f"VM Manager exception: {exc.message}",
                extra={
                    "error_code": exc.error_code,
                    "path": request.url.path,
                    "method": request.method,
                    "client": request.client.host if request.client else None,
                }
            )
            return JSONResponse(
                status_code=400,
                content={
                    "detail": exc.message,
                    "error_code": exc.error_code,
                    "timestamp": datetime.now().isoformat(),
                }
            )

        except HTTPException as exc:
            # Handle FastAPI HTTP exceptions
            logger.warning(
                f"HTTP exception: {exc.detail}",
                extra={
                    "status_code": exc.status_code,
                    "path": request.url.path,
                    "method": request.method,
                    "client": request.client.host if request.client else None,
                }
            )
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "detail": exc.detail,
                    "timestamp": datetime.now().isoformat(),
                }
            )

        except Exception as exc:
            # Handle unexpected exceptions
            logger.error(
                f"Unhandled exception: {str(exc)}",
                extra={
                    "path": request.url.path,
                    "method": request.method,
                    "client": request.client.host if request.client else None,
                    "traceback": traceback.format_exc(),
                }
            )
            return JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error",
                    "error_code": "INTERNAL_SERVER_ERROR",
                    "timestamp": datetime.now().isoformat(),
                }
            )
