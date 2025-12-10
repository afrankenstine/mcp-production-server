from fastapi import HTTPException
from redis.asyncio import Redis
import time
from src.config import settings

class RateLimiter:
    """Rate limiting for MCP server"""
    
    def __init__(self, redis_client: Redis):
        self.redis = redis_client
        self.requests_per_minute = settings.RATE_LIMIT_REQUESTS_PER_MINUTE
    
    async def check_rate_limit(self, client_id: str) -> bool:
        """Check if client has exceeded rate limit"""
        
        if not settings.RATE_LIMIT_ENABLED:
            return True
        
        key = f"rate_limit:{client_id}"
        current = await self.redis.incr(key)
        
        # Set expiration on first request
        if current == 1:
            await self.redis.expire(key, 60)
        
        if current > self.requests_per_minute:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: {self.requests_per_minute}/minute"
            )
        
        return True
    
    async def get_remaining(self, client_id: str) -> int:
        """Get remaining requests for client"""
        
        key = f"rate_limit:{client_id}"
        current = await self.redis.get(key)
        current_count = int(current) if current else 0
        
        return max(0, self.requests_per_minute - current_count)
