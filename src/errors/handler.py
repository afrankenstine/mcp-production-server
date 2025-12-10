from enum import Enum
from typing import Optional, Any
import logging

logger = logging.getLogger(__name__)

class ErrorCode(Enum):
    """Standard MCP error codes"""
    TOOL_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    SERVER_ERROR = -32000
    TIMEOUT = -32001
    RESOURCE_NOT_FOUND = -32002
    UNAUTHORIZED = -32003

class MCPError(Exception):
    """Base MCP error"""
    def __init__(self, code: ErrorCode, message: str, data: Optional[Any] = None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(message)
    
    def to_json_rpc(self):
        """Convert to JSON-RPC error format"""
        return {
            "code": self.code.value,
            "message": self.message,
            "data": self.data
        }

class ToolNotFoundError(MCPError):
    def __init__(self, tool_name: str):
        super().__init__(
            ErrorCode.TOOL_NOT_FOUND,
            f"Tool '{tool_name}' not found"
        )

class InvalidParamsError(MCPError):
    def __init__(self, message: str, details: Optional[str] = None):
        super().__init__(
            ErrorCode.INVALID_PARAMS,
            message,
            {"details": details}
        )

class TimeoutError(MCPError):
    def __init__(self, tool_name: str, timeout_seconds: int):
        super().__init__(
            ErrorCode.TIMEOUT,
            f"Tool '{tool_name}' exceeded {timeout_seconds}s timeout"
        )

class UnauthorizedError(MCPError):
    def __init__(self, resource: str):
        super().__init__(
            ErrorCode.UNAUTHORIZED,
            f"Unauthorized access to {resource}"
        )

class ErrorHandler:
    """Centralized error handling"""
    
    @staticmethod
    def handle_tool_error(tool_name: str, error: Exception) -> dict:
        """Handle tool execution error"""
        
        if isinstance(error, MCPError):
            logger.warning(f"MCP error in {tool_name}: {error.message}")
            return error.to_json_rpc()
        
        elif isinstance(error, ValueError):
            logger.warning(f"Validation error in {tool_name}: {str(error)}")
            return {
                "code": ErrorCode.INVALID_PARAMS.value,
                "message": f"Validation error: {str(error)}"
            }
        
        elif isinstance(error, TimeoutError):
            logger.error(f"Timeout in {tool_name}")
            return {
                "code": ErrorCode.TIMEOUT.value,
                "message": f"Tool execution timeout"
            }
        
        else:
            logger.error(f"Unexpected error in {tool_name}: {str(error)}", exc_info=True)
            return {
                "code": ErrorCode.INTERNAL_ERROR.value,
                "message": "Internal server error",
                "data": {"tool": tool_name}
            }
    
    @staticmethod
    def validate_tool_arguments(arguments: dict, schema: dict) -> tuple[bool, Optional[str]]:
        """Validate tool arguments against schema"""
        
        # Check required fields
        required_fields = schema.get("required", [])
        for field in required_fields:
            if field not in arguments:
                return False, f"Missing required field: {field}"
        
        # Check types
        properties = schema.get("properties", {})
        for field, value in arguments.items():
            if field in properties:
                expected_type = properties[field].get("type")
                if expected_type and not ErrorHandler._check_type(value, expected_type):
                    return False, f"Field '{field}' has wrong type"
        
        return True, None
    
    @staticmethod
    def _check_type(value: Any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        type_mapping = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict
        }
        
        expected = type_mapping.get(expected_type)
        return isinstance(value, expected) if expected else True
