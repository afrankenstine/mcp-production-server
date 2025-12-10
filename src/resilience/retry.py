import asyncio
import logging
from typing import Callable, Any, Optional
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_log,
    after_log
)

logger = logging.getLogger(__name__)

def async_retry_with_backoff(
    max_attempts: int = 3,
    base_wait: float = 0.1,
    max_wait: float = 10.0,
    exceptions: tuple = (Exception,)
):
    """Decorator for async retry with exponential backoff"""
    
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=1, min=base_wait, max=max_wait),
        retry=retry_if_exception_type(exceptions),
        before=before_log(logger, logging.DEBUG),
        after=after_log(logger, logging.DEBUG),
        reraise=True
    )

class RetryManager:
    """Manage retries for tool calls"""
    
    @staticmethod
    async def execute_with_retry(
        func: Callable,
        max_attempts: int = 3,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with retries"""
        
        last_exception = None
        
        for attempt in range(max_attempts):
            try:
                return await func(*args, **kwargs)
            
            except Exception as e:
                last_exception = e
                
                if attempt < max_attempts - 1:
                    # Exponential backoff
                    wait_time = 2 ** attempt
                    logger.warning(
                        f"Attempt {attempt + 1} failed, retrying in {wait_time}s: {str(e)}"
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"All {max_attempts} attempts failed: {str(e)}")
        
        raise last_exception
