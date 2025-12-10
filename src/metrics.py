from prometheus_client import Counter, Histogram, Gauge
import time

# Request metrics
tool_calls_total = Counter(
    'mcp_tool_calls_total',
    'Total tool calls',
    ['tool_name', 'status']
)

tool_call_duration_seconds = Histogram(
    'mcp_tool_call_duration_seconds',
    'Tool call duration in seconds',
    ['tool_name'],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)
)

cache_hits = Counter(
    'mcp_cache_hits_total',
    'Total cache hits',
    ['cache_type']
)

cache_misses = Counter(
    'mcp_cache_misses_total',
    'Total cache misses',
    ['cache_type']
)

# Error metrics
tool_errors = Counter(
    'mcp_tool_errors_total',
    'Total tool errors',
    ['tool_name', 'error_type']
)

timeouts = Counter(
    'mcp_timeouts_total',
    'Total tool timeouts',
    ['tool_name']
)

# Database metrics
db_connections_active = Gauge(
    'mcp_db_connections_active',
    'Active database connections'
)

db_query_duration_seconds = Histogram(
    'mcp_db_query_duration_seconds',
    'Database query duration',
    ['operation'],
    buckets=(0.001, 0.01, 0.05, 0.1, 0.5, 1.0)
)

# Queue metrics
redis_operations = Counter(
    'mcp_redis_operations_total',
    'Total Redis operations',
    ['operation', 'status']
)

redis_latency_seconds = Histogram(
    'mcp_redis_latency_seconds',
    'Redis operation latency',
    ['operation'],
    buckets=(0.001, 0.005, 0.01, 0.05, 0.1)
)

class MetricsMiddleware:
    """Middleware to collect metrics"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        """Record metrics for request"""
        
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        start_time = time.time()
        
        # Wrap send to capture response
        async def send_with_metrics(message):
            if message["type"] == "http.response.start":
                # Record request duration
                duration = time.time() - start_time
                status_code = message["status"]
            
            await send(message)
        
        await self.app(scope, receive, send_with_metrics)

# Endpoint to expose metrics
from fastapi import APIRouter
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

router = APIRouter()

@router.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    from fastapi import Response
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
