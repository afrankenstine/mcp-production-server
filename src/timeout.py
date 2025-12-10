import asyncio
from functools import wraps
import logging

logger = logging.getLogger(__name__)

class TimeoutExceededError(Exception):
    """Raised when operation exceeds timeout"""
    pass

def async_timeout(seconds: int):
    """Decorator for async function timeout"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(
                    func(*args, **kwargs),
                    timeout=seconds
                )
            except asyncio.TimeoutError:
                tool_name = kwargs.get('tool_name') or 'unknown'
                logger.error(f"Tool {tool_name} exceeded {seconds}s timeout")
                raise TimeoutExceededError(
                    f"Tool execution exceeded {seconds}s timeout"
                )
        return wrapper
    return decorator

class TimeoutManager:
    """Manage timeouts for tool execution"""
    
    TOOL_TIMEOUT = 5  # MCP requirement: <5s for tool calls
    REQUEST_TIMEOUT = 60  # Total request timeout
    
    @staticmethod
    async def execute_with_timeout(
        coro,
        timeout_seconds: int = TOOL_TIMEOUT,
        tool_name: str = "unknown"
    ):
        """Execute coroutine with timeout"""
        try:
            return await asyncio.wait_for(coro, timeout=timeout_seconds)
        except asyncio.TimeoutError:
            logger.error(f"Timeout executing {tool_name}")
            raise TimeoutExceededError(
                f"{tool_name} exceeded {timeout_seconds}s timeout"
            )
