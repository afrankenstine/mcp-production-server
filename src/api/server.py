from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from mcp.server import Server
import logging
import json
from typing import Any, Dict

app = FastAPI(
    title="MCP Server",
    description="Production-grade Model Context Protocol Server",
    version="1.0.0"
)

logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = Server("ProductionMCP")

@app.on_event("startup")
async def startup():
    """Initialize MCP server on startup"""
    logger.info("MCP server starting up")

@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    logger.info("MCP server shutting down")

@app.post("/mcp")
async def handle_mcp_message(data: Dict[str, Any]):
    """
    Handle MCP messages
    
    This endpoint receives JSON-RPC 2.0 messages from Claude or MCP clients
    and routes them to appropriate handlers.
    """
    
    try:
        # Validate JSON-RPC format
        if not isinstance(data, dict):
            raise HTTPException(status_code=400, detail="Invalid request format")
        
        jsonrpc = data.get("jsonrpc", "2.0")
        method = data.get("method")
        params = data.get("params", {})
        request_id = data.get("id")
        
        logger.info(f"MCP request: {method}")
        
        # Route to appropriate handler
        if method == "tools/list":
            result = await handle_list_tools()
        elif method == "tools/call":
            result = await handle_call_tool(params)
        elif method == "resources/list":
            result = await handle_list_resources()
        elif method == "resources/read":
            result = await handle_read_resource(params)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown method: {method}")
        
        # Format JSON-RPC response
        response = {
            "jsonrpc": jsonrpc,
            "result": result,
            "id": request_id
        }
        
        return JSONResponse(response)
    
    except Exception as e:
        logger.error(f"Error handling MCP request: {str(e)}", exc_info=True)
        return JSONResponse({
            "jsonrpc": "2.0",
            "error": {
                "code": -32603,
                "message": str(e)
            },
            "id": data.get("id")
        }, status_code=500)

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "service": "mcp-server"}

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    # TODO: Return Prometheus metrics
    return {"message": "Metrics endpoint"}

async def handle_list_tools() -> list[dict]:
    """List available tools"""
    return [
        {
            "name": "get_customer",
            "description": "Fetch customer by ID",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"}
                },
                "required": ["customer_id"]
            }
        }
    ]

async def handle_call_tool(params: dict) -> dict:
    """Execute a tool"""
    tool_name = params.get("name")
    arguments = params.get("arguments", {})
    
    if tool_name == "get_customer":
        return {"success": True, "data": {"id": "cust_123"}}
    else:
        raise HTTPException(status_code=400, detail=f"Unknown tool: {tool_name}")

async def handle_list_resources() -> list[dict]:
    """List available resources"""
    return []

async def handle_read_resource(params: dict) -> str:
    """Read a resource"""
    return "resource content"
