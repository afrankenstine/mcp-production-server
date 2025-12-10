from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import time
import logging
from src.errors.handler import ErrorHandler, MCPError

logger = logging.getLogger(__name__)

class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Global error handling middleware"""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """Process request and handle errors"""
        
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            # Log successful requests
            duration = time.time() - start_time
            logger.info(
                f"{request.method} {request.url.path} - {response.status_code} ({duration:.2f}s)"
            )
            
            return response
        
        except MCPError as e:
            # Known MCP error
            logger.warning(f"MCP error: {e.message}")
            return JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "error": e.to_json_rpc(),
                    "id": None
                },
                status_code=400
            )
        
        except Exception as e:
            # Unexpected error
            logger.error(f"Unhandled error: {str(e)}", exc_info=True)
            return JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32603,
                        "message": "Internal server error"
                    },
                    "id": None
                },
                status_code=500
            )
