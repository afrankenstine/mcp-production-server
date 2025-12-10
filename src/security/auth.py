from fastapi import HTTPException, Depends, Header
from typing import Optional
import logging
from src.config import settings

logger = logging.getLogger(__name__)

class AuthManager:
    """Handle API authentication and authorization"""
    
    @staticmethod
    def verify_api_key(x_api_key: Optional[str] = Header(None)) -> str:
        """Verify API key from header"""
        
        if not settings.API_KEY:
            # API key not configured, skip validation
            return "anonymous"
        
        if not x_api_key:
            logger.warning("Missing API key")
            raise HTTPException(status_code=401, detail="Missing API key")
        
        if x_api_key != settings.API_KEY:
            logger.warning(f"Invalid API key: {x_api_key[:5]}...")
            raise HTTPException(status_code=403, detail="Invalid API key")
        
        return "authenticated"
    
    @staticmethod
    def verify_claude_origin(origin: Optional[str] = Header(None)) -> bool:
        """Verify request comes from Claude"""
        
        # TODO: Implement proper Claude request verification
        # This would involve verifying JWT tokens or signatures
        return True
    
    @staticmethod
    def require_auth():
        """Dependency for requiring authentication"""
        def verify(auth_status: str = Depends(AuthManager.verify_api_key)):
            if auth_status == "anonymous":
                raise HTTPException(status_code=401, detail="Authentication required")
        return verify

class ToolAuthorization:
    """Authorization for specific tools"""
    
    TOOL_PERMISSIONS = {
        "get_customer": ["read:customers"],
        "create_order": ["write:orders"],
        "delete_order": ["admin", "delete:orders"],
        "create_customer": ["admin", "write:customers"],
    }
    
    @staticmethod
    def can_access_tool(tool_name: str, user_roles: list) -> bool:
        """Check if user can access tool"""
        
        required_roles = ToolAuthorization.TOOL_PERMISSIONS.get(tool_name, [])
        
        # If no restrictions, allow access
        if not required_roles:
            return True
        
        # Check if user has any required role
        return any(role in user_roles for role in required_roles)
