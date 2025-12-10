import contextvars
import uuid
from typing import Optional

# Context variables
request_id: contextvars.ContextVar[str] = contextvars.ContextVar('request_id')
user_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar('user_id', default=None)
claude_session_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar('claude_session_id', default=None)

class RequestContext:
    """Manage request context"""
    
    @staticmethod
    def get_request_id() -> str:
        """Get current request ID"""
        return request_id.get()
    
    @staticmethod
    def set_request_id(req_id: Optional[str] = None):
        """Set request ID"""
        req_id = req_id or str(uuid.uuid4())
        request_id.set(req_id)
        return req_id
    
    @staticmethod
    def set_claude_session(session_id: str):
        """Set Claude session ID"""
        claude_session_id.set(session_id)
    
    @staticmethod
    def get_all() -> dict:
        """Get all context variables"""
        return {
            "request_id": request_id.get(),
            "user_id": user_id.get(),
            "claude_session_id": claude_session_id.get()
        }

# Middleware to inject context
from fastapi import Request
import uuid

async def context_middleware(request: Request, call_next):
    """Inject request context"""
    
    # Generate or get request ID
    req_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    RequestContext.set_request_id(req_id)
    
    # Extract Claude session if available
    claude_session = request.headers.get("X-Claude-Session-ID")
    if claude_session:
        RequestContext.set_claude_session(claude_session)
    
    response = await call_next(request)
    
    # Add request ID to response
    response.headers["X-Request-ID"] = req_id
    
    return response
