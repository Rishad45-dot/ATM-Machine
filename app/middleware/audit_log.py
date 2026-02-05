"""
Audit logging middleware.

Logs all API requests for security and debugging.
"""
import time
import logging
from datetime import datetime
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

# Configure logger
logger = logging.getLogger("atm.audit")


class AuditLogMiddleware(BaseHTTPMiddleware):
    """
    Middleware that logs all API requests.
    
    Logs include:
    - Timestamp
    - Method and path
    - Client IP
    - Response status
    - Processing time
    """
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Start timer
        start_time = time.time()
        
        # Get client IP
        forwarded = request.headers.get("X-Forwarded-For")
        client_ip = forwarded.split(",")[0].strip() if forwarded else (
            request.client.host if request.client else "unknown"
        )
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Log the request
        logger.info(
            f"{datetime.utcnow().isoformat()} | "
            f"{request.method} {request.url.path} | "
            f"IP: {client_ip} | "
            f"Status: {response.status_code} | "
            f"Duration: {process_time:.3f}s"
        )
        
        # Add processing time header
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
