import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.tools.customer import CustomerTool
from src.errors.handler import InvalidParamsError

class TestCustomerTool:
    """Test customer management tool"""
    
    @pytest.fixture
    async def tool(self):
        """Create tool instance"""
        return CustomerTool()
    
    @pytest.mark.asyncio
    async def test_get_customer_success(self, tool):
        """Test successful customer retrieval"""
        
        # Mock database
        with patch.object(tool, 'db', new_callable=AsyncMock) as mock_db:
            mock_db.get_customer.return_value = {
                "id": "cust_123",
                "name": "John Doe",
                "email": "john@example.com"
            }
            
            result = await tool.get_customer("cust_123")
            
            assert result["id"] == "cust_123"
            assert result["name"] == "John Doe"
    
    @pytest.mark.asyncio
    async def test_get_customer_not_found(self, tool):
        """Test customer not found"""
        
        with patch.object(tool, 'db', new_callable=AsyncMock) as mock_db:
            mock_db.get_customer.return_value = None
            
            with pytest.raises(Exception):
                await tool.get_customer("nonexistent")
    
    @pytest.mark.asyncio
    async def test_create_customer_validation(self, tool):
        """Test input validation"""
        
        # Missing required field
        with pytest.raises(InvalidParamsError):
            await tool.create_customer({"name": "John"})  # Missing email
    
    @pytest.mark.asyncio
    async def test_create_customer_success(self, tool):
        """Test successful customer creation"""
        
        with patch.object(tool, 'db', new_callable=AsyncMock) as mock_db:
            mock_db.create_customer.return_value = {
                "id": "cust_new",
                "name": "Jane Doe",
                "email": "jane@example.com"
            }
            
            result = await tool.create_customer({
                "name": "Jane Doe",
                "email": "jane@example.com"
            })
            
            assert result["id"] == "cust_new"
