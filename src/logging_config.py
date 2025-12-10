import logging
import json
import sys
from pythonjsonlogger import jsonlogger
from src.config import settings

def setup_logging():
    """Configure structured JSON logging"""
    
    # Root logger
    logger = logging.getLogger()
    logger.setLevel(settings.LOG_LEVEL)
    
    # JSON formatter
    handler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        fmt='%(timestamp)s %(level)s %(name)s %(message)s %(request_id)s %(tool_name)s %(duration_ms)s',
        timestamp=True
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger

# Create logger
logger = setup_logging()

class StructuredLogger:
    """Wrapper for structured logging"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def tool_call(self, tool_name: str, arguments: dict, duration_ms: float, error: str = None):
        """Log tool call"""
        self.logger.info(
            "Tool called",
            extra={
                "tool_name": tool_name,
                "arguments": json.dumps(arguments),
                "duration_ms": duration_ms,
                "error": error
            }
        )
    
    def database_query(self, operation: str, duration_ms: float, rows_affected: int = None):
        """Log database operation"""
        self.logger.debug(
            "Database query",
            extra={
                "operation": operation,
                "duration_ms": duration_ms,
                "rows_affected": rows_affected
            }
        )
