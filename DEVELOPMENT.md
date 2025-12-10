# Development Guide

## Development Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose

### Setting Up Development Environment

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Start infrastructure services:
```bash
docker-compose up -d db redis
```

3. Initialize database:
```bash
python -c "from src.database.connection import init_db; import asyncio; asyncio.run(init_db())"
```

4. Run the development server:
```bash
uvicorn src.api.server:app --reload
```

## Code Style

We follow PEP 8 style guidelines. Use the following tools:

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Testing

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Specific test file
pytest tests/unit/test_tools.py

# Specific test  
pytest tests/unit/test_tools.py::TestCustomerTool::test_get_customer_success
```

### Writing Tests

- Place unit tests in `tests/unit/`
- Place integration tests in `tests/integration/`
- Place load tests in `tests/load/`
- Use descriptive test names
- Mock external dependencies

Example:
```python
@pytest.mark.asyncio
async def test_get_customer_success(tool):
    """Test successful customer retrieval"""
    with patch.object(tool, 'db', new_callable=AsyncMock) as mock_db:
        mock_db.get_customer.return_value = {"id": "cust_123"}
        result = await tool.get_customer("cust_123")
        assert result["id"] == "cust_123"
```

## Database Migrations

We use Alembic for database migrations:

```bash
# Create a new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Adding New Tools

1. Create tool implementation in `src/tools/`
2. Register tool in MCP server handlers
3. Add tool schema to `list_tools` handler
4. Add tests in `tests/unit/`
5. Update documentation

## Local Testing with Claude

1. Set your Claude API key in `.env`
2. Start the server locally
3. Configure Claude to use your local MCP server
4. Test tool calls through Claude

## Performance Testing

Run load tests:
```bash
locust -f tests/load/locustfile.py --host=http://localhost:8000 --users 100 --spawn-rate 10
```

## Debugging

### Enable Debug Logging

Set in `.env`:
```
DEBUG=true
LOG_LEVEL=DEBUG
```

### Use Debugger

```python
import pdb; pdb.set_trace()
```

Or with VSCode, add breakpoints and use the debugger.

### Monitor Metrics

Access Prometheus at `http://localhost:9090`
Access Grafana at `http://localhost:3000`

## Common Issues

### Database Connection Errors

- Check PostgreSQL is running: `docker-compose ps`
- Verify DATABASE_URL in `.env`
- Check network connectivity

### Redis Connection Errors

- Check Redis is running: `docker-compose ps`
- Verify REDIS_URL in `.env`

### Port Already in Use

Kill the process using port 8000:
```bash
lsof -ti:8000 | xargs kill -9
```

## Git Workflow

1. Create feature branch: `git checkout -b feature/your-feature`
2. Make changes and commit: `git commit -m "Add feature"`
3. Push branch: `git push origin feature/your-feature`
4. Create pull request
5. After review, merge to main

## Release Process

1. Update version in `setup.py`
2. Update CHANGELOG.md
3. Create git tag: `git tag v1.2.3`
4. Push tag:` git push origin v1.2.3`
5. Build Docker image: `docker build -t mcp-server:v1.2.3 .`
6. Deploy to production

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://www.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [MCP Specification](https://modelcontextprotocol.io/)
