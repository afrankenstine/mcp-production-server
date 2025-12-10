from locust import HttpUser, task, between
import json
import random

class MCPServerUser(HttpUser):
    """Simulate MCP client load"""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests
    
    @task(3)
    def list_tools(self):
        """List tools (high frequency)"""
        self.client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "tools/list",
            "id": 1
        })
    
    @task(2)
    def call_get_customer(self):
        """Call get_customer tool"""
        customer_id = f"cust_{random.randint(1, 1000)}"
        self.client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": "get_customer",
                "arguments": {"customer_id": customer_id}
            },
            "id": 2
        })
    
    @task(1)
    def call_create_order(self):
        """Call create_order tool"""
        self.client.post("/mcp", json={
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": "create_order",
                "arguments": {
                    "customer_id": f"cust_{random.randint(1, 1000)}",
                    "items": [
                        {
                            "product_id": f"prod_{random.randint(1, 100)}",
                            "quantity": random.randint(1, 5)
                        }
                    ]
                }
            },
            "id": 3
        })

# Run with: locust -f tests/load/locustfile.py --host=http://localhost:8000
