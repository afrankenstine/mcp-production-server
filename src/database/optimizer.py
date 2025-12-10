from sqlalchemy import select, text
import logging
from src.database.models import Customer, Order

logger = logging.getLogger(__name__)

class QueryOptimizer:
    """Database query optimization patterns"""
    
    @staticmethod
    def get_customer_with_orders(db_session, customer_id: str):
        """
        ❌ BAD: N+1 query problem
        - First query: SELECT * FROM customers WHERE id = ?
        - Second query (for each customer): SELECT * FROM orders WHERE customer_id = ?
        """
        
        customer = db_session.query(Customer).filter_by(id=customer_id).first()
        # Accessing customer.orders triggers another query
        orders = customer.orders  # N+1 query!
    
    @staticmethod
    def get_customer_with_orders_optimized(db_session, customer_id: str):
        """
        ✅ GOOD: Single query with join
        """
        
        query = (
            select(Customer)
            .where(Customer.id == customer_id)
            .options(
                # Eager load orders
                joinedload(Customer.orders)
            )
        )
        
        customer = db_session.execute(query).scalar_one_or_none()
        # customer.orders already loaded, no additional query
    
    @staticmethod
    def get_customers_batch(db_session, customer_ids: list):
        """
        ✅ GOOD: Batch query instead of loop
        """
        
        query = select(Customer).where(Customer.id.in_(customer_ids))
        customers = db_session.execute(query).scalars().all()
        # Single query for all customers

# Database indexes
DATABASE_INDEXES = """
-- Essential indexes for performance

CREATE INDEX idx_customers_id ON customers(id);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_tool_calls_tool_name ON tool_calls(tool_name);
CREATE INDEX idx_tool_calls_created_at ON tool_calls(created_at);

-- Composite indexes for common queries
CREATE INDEX idx_orders_customer_status ON orders(customer_id, status);
CREATE INDEX idx_tool_calls_tool_created ON tool_calls(tool_name, created_at);
"""
