from typing import Any, Dict, List
from datetime import datetime
import json

class MCPSerializer:
    """Serialize/deserialize MCP data"""
    
    @staticmethod
    def serialize_tool_result(result: Any, mime_type: str = "text/plain") -> List[Dict]:
        """
        Serialize tool result to MCP format
        
        MCP requires results in specific format:
        [
            {"type": "text", "text": "..."},
            {"type": "image", "data": "base64_data", "mimeType": "image/png"},
            {"type": "resource", "resource": ...}
        ]
        """
        
        if isinstance(result, str):
            return [{"type": "text", "text": result}]
        
        elif isinstance(result, dict):
            return [{"type": "text", "text": json.dumps(result, indent=2)}]
        
        elif isinstance(result, list):
            return [{"type": "text", "text": json.dumps(result, indent=2)}]
        
        elif isinstance(result, bytes):
            import base64
            return [{
                "type": "image",
                "data": base64.b64encode(result).decode(),
                "mimeType": mime_type
            }]
        
        else:
            return [{"type": "text", "text": str(result)}]
    
    @staticmethod
    def deserialize_tool_arguments(arguments: Dict) -> Dict:
        """Deserialize tool arguments from MCP format"""
        return arguments  # Usually already in correct format
    
    @staticmethod
    def format_error_response(error: str, code: int = -32603) -> Dict:
        """Format error response"""
        return {
            "error": {
                "code": code,
                "message": error
            }
        }
