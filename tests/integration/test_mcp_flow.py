import pytest
import httpx
from fastapi.testclient import TestClient
from src.api.server import app

class TestMCPFlow:
    """Test complete MCP interaction flow"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_list_tools(self, client):
        """Test listing available tools"""
        
        response = client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "tools/list",
            "id": 1
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert isinstance(data["result"], list)
        assert len(data["result"]) > 0
        
        # Verify tool structure
        tool = data["result"][0]
        assert "name" in tool
        assert "description" in tool
        assert "inputSchema" in tool
    
    def test_call_tool_success(self, client):
        """Test successful tool call"""
        
        response = client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": "get_customer",
                "arguments": {"customer_id": "cust_123"}
            },
            "id": 2
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
    
    def test_call_unknown_tool(self, client):
        """Test calling unknown tool"""
        
        response = client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": "unknown_tool",
                "arguments": {}
            },
            "id": 3
        })
        
        assert response.status_code in [200, 400]
        data = response.json()
        assert "error" in data
    
    def test_list_resources(self, client):
        """Test listing resources"""
        
        response = client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "resources/list",
            "id": 4
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert isinstance(data["result"], list)
    
    def test_read_resource(self, client):
        """Test reading resource"""
        
        response = client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "resources/read",
            "params": {"uri": "database://schema/customers"},
            "id": 5
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
