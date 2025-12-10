from pydantic import BaseModel, field_validator
import re

class CustomerToolInput(BaseModel):
    """Validated input for customer tool"""
    customer_id: str
    
    @field_validator('customer_id')
    @classmethod
    def validate_customer_id(cls, v):
        """Validate customer ID format"""
        if not re.match(r'^cust_[a-z0-9]{20}$', v):
            raise ValueError('Invalid customer ID format')
        return v

class OrderToolInput(BaseModel):
    """Validated input for order tool"""
    customer_id: str
    items: list
    
    @field_validator('customer_id')
    @classmethod
    def validate_customer_id(cls, v):
        if not re.match(r'^cust_[a-z0-9]{20}$', v):
            raise ValueError('Invalid customer ID format')
        return v
    
    @field_validator('items')
    @classmethod
    def validate_items(cls, v):
        if not isinstance(v, list) or len(v) == 0:
            raise ValueError('Items list cannot be empty')
        
        for item in v:
            if not isinstance(item, dict):
                raise ValueError('Item must be object')
            if 'product_id' not in item or 'quantity' not in item:
                raise ValueError('Item missing required fields')
            if not isinstance(item['quantity'], int) or item['quantity'] < 1:
                raise ValueError('Quantity must be positive integer')
        
        return v

class Sanitizer:
    """Sanitize tool arguments"""
    
    @staticmethod
    def sanitize_string(value: str, max_length: int = 1000) -> str:
        """Remove potentially harmful characters"""
        
        # Truncate if too long
        value = value[:max_length]
        
        # Remove null bytes
        value = value.replace('\x00', '')
        
        # Remove control characters
        value = ''.join(ch for ch in value if ord(ch) >= 32)
        
        return value
    
    @staticmethod
    def sanitize_sql(value: str) -> str:
        """Additional SQL injection protection"""
        
        # This is basic; use ORM for real protection
        dangerous_keywords = ['DROP', 'DELETE', 'TRUNCATE', 'INSERT', 'UPDATE']
        
        for keyword in dangerous_keywords:
            if keyword in value.upper():
                raise ValueError(f"Potentially dangerous SQL: {keyword}")
        
        return value
