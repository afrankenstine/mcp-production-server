#!/usr/bin/env python3
"""Setup file for MCP Production Server"""

from setuptools import setup, find_packages

setup(
    name="mcp-production-server",
    version="1.0.0",
    description="Production-grade Model Context Protocol Server",
    author="Yogesh Bhandari",
    python_requires=">=3.11",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "mcp==0.1.0",
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "httpx==0.25.2",
        "sqlalchemy==2.0.23",
        "alembic==1.12.1",
        "psycopg2-binary==2.9.9",
        "redis==5.0.1",
        "pydantic==2.5.0",
        "pydantic-settings==2.1.0",
        "anyio==3.7.1",
        "python-json-logger==2.0.7",
        "prometheus-client==0.19.0",
        "pytest==7.4.3",
        "pytest-asyncio==0.21.1",
        "pytest-cov==4.1.0",
        "pytest-mock==3.12.0",
        "locust==2.17.0",
        "python-dotenv==1.0.0",
        "tenacity==8.2.3",
    ],
)
