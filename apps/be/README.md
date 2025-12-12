# Conversify Backend

Complete documentation for the FastAPI + FastMCP backend service.

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [MCP Server (FastMCP)](#mcp-server-fastmcp)
- [FastMCP Guide](#fastmcp-guide)
- [Configuration](#configuration)
- [Development](#development)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

---

## Overview

The Conversify backend is a **modern, async-first architecture** that runs two servers concurrently:

1. **FastAPI HTTP Server** - Handles REST API requests (Port 8000)
2. **FastMCP Server** - Handles Model Context Protocol requests (stdio transport)

### Key Features

- ✅ Dual server architecture (HTTP + MCP)
- ✅ Decorator-based routing (FastAPI-like)
- ✅ Type-safe validation (Pydantic)
- ✅ Async/await throughout (non-blocking)
- ✅ Auto-generated API docs (OpenAPI)
- ✅ Graceful startup/shutdown
- ✅ Production-ready

---

## Quick Start

### Installation

```bash
cd apps/be

# Install dependencies
uv sync
```

### Run the Server

```bash
# Development
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# Production
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000
```

**Expected output:**
```
✓ MCP server started
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Quick Test

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test API data endpoint
curl http://localhost:8000/api/data

# Test proxy endpoint
curl -X POST http://localhost:8000/api/proxy/ \
  -H "Content-Type: application/json" \
  -d '{
    "host": "https://api.github.com/users/torvalds",
    "method": "GET"
  }'
```

### API Documentation

Visit these URLs when the server is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Architecture

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Conversify Backend (main.py)                  │
│                                                                   │
│  ┌──────────────────────────┐  ┌───────────────────────────┐   │
│  │   FastAPI Application    │  │   FastMCP Server          │   │
│  │   (Port 8000)            │  │   (stdio transport)       │   │
│  │                          │  │                           │   │
│  │  Startup Event           │  │  Background Task          │   │
│  │  ├─ Init CORS           │  │  ├─ mcp.run()             │   │
│  │  ├─ Load Routes         │  │  ├─ Listen for requests   │   │
│  │  └─ Start MCP ──────────┼──┼─>└─ Process MCP calls     │   │
│  │                          │  │                           │   │
│  └──────────────────────────┘  └───────────────────────────┘   │
│                                                                   │
│  API Routes: /health, /api/data, /api/proxy/                    │
│  MCP Tools: get_api_info(), echo_message()                      │
└─────────────────────────────────────────────────────────────────┘
                            ▼                    ▼
                            
┌──────────────────────┐               ┌──────────────────────┐
│   HTTP Clients       │               │   MCP Clients        │
│   (Frontend, curl)   │               │   (AI Assistants)    │
└──────────────────────┘               └──────────────────────┘
```

### Components

#### 1. FastAPI Application (`src/main.py`)

Handles HTTP requests, CORS, routing, and lifecycle management.

```python
app = FastAPI(title="Conversify API", version="0.1.0")
app.add_middleware(CORSMiddleware, ...)
app.include_router(router)

@app.on_event("startup")
async def startup_event():
    mcp_server.start_background()  # Start MCP in background

@app.on_event("shutdown")
async def shutdown_event():
    await mcp_server.stop()  # Graceful shutdown
```

#### 2. FastMCP Server (`src/mcp/server.py`)

Handles MCP protocol requests from AI assistants.

```python
mcp = FastMCP("conversify-mcp-server")

@mcp.tool()
async def get_api_info() -> dict:
    """Get information about available API endpoints."""
    return {"endpoints": [...]}
```

#### 3. API Routes (`src/api/`)

Organized modular routing:

```
src/api/
├── api_routes.py          # Main router
├── dependencies.py        # Shared dependencies
└── routes/
    └── proxy.py          # Proxy endpoint
```

### Concurrency Model

Both servers run concurrently using `asyncio`:

```
Main Event Loop (asyncio)
│
├─> FastAPI Server (primary)
│   └─> Handle HTTP requests
│
└─> MCP Server (background task)
    └─> Process MCP requests

Both run without blocking each other!
```

### File Structure

```
apps/be/
├── src/
│   ├── main.py                    # Application entry point
│   ├── api/
│   │   ├── api_routes.py         # Main router
│   │   ├── dependencies.py       # Shared dependencies
│   │   └── routes/
│   │       └── proxy.py          # Proxy endpoint
│   ├── core/
│   │   └── config.py             # Settings
│   └── mcp/
│       └── server.py             # FastMCP server
│
├── examples/
│   ├── mcp_client_example.py     # MCP usage examples
│   └── README.md                 # Examples documentation
│
├── pyproject.toml                # Dependencies
├── uv.lock                       # Lock file
└── README.md                     # This file
```

---

## API Endpoints

### 1. Health Check

**Endpoint:** `GET /health`

**Description:** Check if the API is running

**Response:**
```json
{
  "status": "ok",
  "message": "API is healthy"
}
```

### 2. Sample Data

**Endpoint:** `GET /api/data`

**Description:** Get sample data for testing

**Response:**
```json
{
  "message": "Hello from Conversify API!",
  "items": [
    {"id": 1, "name": "Item One", "description": "First sample item"},
    {"id": 2, "name": "Item Two", "description": "Second sample item"}
  ]
}
```

### 3. Proxy Endpoint

**Endpoint:** `POST /api/proxy/`

**Description:** Advanced proxy endpoint with path parameter substitution

**Request:**
```json
{
  "host": "https://api.example.com/users/{user_id}/posts/{post_id}",
  "method": "GET",
  "headers": {
    "Authorization": "Bearer your-token",
    "Content-Type": "application/json"
  },
  "query_params": {
    "limit": "10",
    "offset": "0"
  },
  "path_params": {
    "user_id": "123",
    "post_id": "456"
  },
  "body": {
    "key": "value"
  }
}
```

**Response:**
```json
{
  "status_code": 200,
  "headers": {
    "content-type": "application/json"
  },
  "body": {
    "response": "data"
  }
}
```

#### Path Parameter Substitution

The proxy endpoint automatically substitutes `{param_name}` placeholders:

**Example:**
- Input URL: `https://api.example.com/users/{user_id}/posts/{post_id}`
- Path params: `{"user_id": "123", "post_id": "456"}`
- **Result URL:** `https://api.example.com/users/123/posts/456`

#### Parameters

- `host` (required): Base URL with optional `{param}` placeholders
- `method` (optional): HTTP method (default: "GET")
- `headers` (optional): Headers to include in request
- `query_params` (optional): Query parameters
- `path_params` (optional): Path parameters for URL substitution
- `body` (optional): Request body (for POST, PUT, PATCH)

---

## MCP Server (FastMCP)

### What is FastMCP?

**FastMCP** is a modern, Pythonic library for building Model Context Protocol (MCP) servers. It provides a FastAPI-like decorator API for exposing tools to AI assistants.

### Why FastMCP?

**Before (Basic MCP):** ~25 lines of boilerplate per tool
**After (FastMCP):** 4-6 lines per tool

**Key Benefits:**
- 🎯 FastAPI-like decorator syntax
- 🔄 Automatic serialization
- 📝 Auto-generated schemas from type hints
- 🚀 70-84% less boilerplate code
- 🛠️ Built-in stdio handling

### Available MCP Tools

#### 1. `get_api_info()`

Returns information about all available API endpoints.

```python
@mcp.tool()
async def get_api_info() -> dict:
    """Get information about available API endpoints."""
    return {
        "endpoints": [...],
        "version": "0.1.0",
        "status": "running"
    }
```

#### 2. `echo_message(message: str)`

Echoes back a message (useful for testing).

```python
@mcp.tool()
async def echo_message(message: str) -> str:
    """Echo back a message."""
    return f"Echo: {message}"
```

### Testing MCP Tools

#### Option 1: Run the Example Script

```bash
cd apps/be
python examples/mcp_client_example.py
```

This script demonstrates how MCP tools work and shows example outputs.

#### Option 2: Use MCP Inspector (Recommended)

```bash
# Install MCP Inspector globally
npm install -g @modelcontextprotocol/inspector

# Run the inspector
mcp-inspector
```

Then connect to your server via stdio and test the available tools:
- `get_api_info()` - Get API endpoint information
- `echo_message(message: "test")` - Echo a message

#### Option 3: Test Programmatically

Create a test script:

```python
import asyncio
from fastmcp import FastMCP

async def test():
    # Import the tools
    from src.mcp.server import mcp
    
    # Call tools directly (for testing only)
    result = await mcp.get_tool("get_api_info").fn()
    print(result)

asyncio.run(test())
```

---

## FastMCP Guide

### Adding New Tools

Adding tools to the MCP server is incredibly simple. Just add a decorated function to `src/mcp/server.py`:

#### Example 1: Simple Tool

```python
@mcp.tool()
async def get_current_time() -> str:
    """Get the current server time."""
    from datetime import datetime
    return datetime.now().isoformat()
```

#### Example 2: Tool with Parameters

```python
@mcp.tool()
async def calculate_sum(a: int, b: int) -> int:
    """Calculate the sum of two numbers.
    
    Args:
        a: First number
        b: Second number
    
    Returns:
        The sum of a and b
    """
    return a + b
```

#### Example 3: Tool with External API

```python
import httpx

@mcp.tool()
async def fetch_github_user(username: str) -> dict:
    """Fetch GitHub user information.
    
    Args:
        username: GitHub username
    
    Returns:
        User information from GitHub API
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.github.com/users/{username}")
        return response.json()
```

#### Example 4: Database Query Tool

```python
@mcp.tool()
async def query_users(limit: int = 10) -> list:
    """Get users from database.
    
    Args:
        limit: Maximum number of results (default: 10)
    
    Returns:
        List of user dictionaries
    """
    # Your database logic here
    async with database.connect() as conn:
        results = await conn.fetch_all("SELECT * FROM users LIMIT ?", limit)
        return [dict(row) for row in results]
```

### What FastMCP Does Automatically

When you add a tool with `@mcp.tool()`, FastMCP automatically:

✅ **Generates JSON schema** from type hints  
✅ **Validates inputs** based on types  
✅ **Serializes outputs** to JSON  
✅ **Handles errors** in MCP format  
✅ **Documents the tool** from docstring  

### Best Practices

#### 1. Always Use Type Hints

```python
# ✅ Good
@mcp.tool()
async def process_data(data: dict, limit: int = 10) -> list:
    ...

# ❌ Bad
@mcp.tool()
async def process_data(data, limit=10):
    ...
```

#### 2. Write Clear Docstrings

```python
# ✅ Good
@mcp.tool()
async def search_items(query: str) -> list:
    """Search for items matching the query.
    
    This tool searches the database for items whose name
    or description contains the query string.
    
    Args:
        query: Search query string (case-insensitive)
    
    Returns:
        List of matching items with id, name, and description
    """
    ...
```

#### 3. Handle Errors Gracefully

```python
@mcp.tool()
async def risky_operation(data: dict) -> dict:
    """Perform a risky operation."""
    try:
        result = await some_external_api(data)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

#### 4. Use Async/Await Properly

```python
# ✅ Good - Proper async
@mcp.tool()
async def fetch_data(url: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

# ❌ Bad - Blocking call
@mcp.tool()
async def fetch_data(url: str) -> dict:
    import requests  # Blocks event loop!
    response = requests.get(url)
    return response.json()
```

### Common Patterns

#### Pattern 1: Caching Results

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def _expensive_computation(n: int) -> int:
    return sum(range(n))

@mcp.tool()
async def compute(n: int) -> int:
    """Compute expensive operation with caching."""
    return _expensive_computation(n)
```

#### Pattern 2: Rate Limiting

```python
import time
from collections import defaultdict

_rate_limits = defaultdict(list)

@mcp.tool()
async def rate_limited_api_call(endpoint: str) -> dict:
    """Make API call with rate limiting (10 requests per minute)."""
    now = time.time()
    
    # Clean old timestamps
    _rate_limits[endpoint] = [
        ts for ts in _rate_limits[endpoint] 
        if now - ts < 60
    ]
    
    # Check limit
    if len(_rate_limits[endpoint]) >= 10:
        return {"error": "Rate limit exceeded"}
    
    # Make call
    _rate_limits[endpoint].append(now)
    async with httpx.AsyncClient() as client:
        response = await client.get(endpoint)
        return response.json()
```

---

## Configuration

### Settings (`src/core/config.py`)

```python
class Settings(BaseSettings):
    # App metadata
    app_name: str = "Conversify API"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # Server config
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS
    cors_origins: list[str] = [
        "http://localhost:5173",  # Vite dev server
        "http://localhost:8000"   # Production
    ]
    
    # Paths
    static_dir: str = "static"
```

**Configuration can be set via:**
1. Default values (in code)
2. Environment variables
3. `.env` file

### Dependencies (`pyproject.toml`)

```toml
[project]
dependencies = [
  "fastapi==0.115.0",        # Web framework
  "uvicorn[standard]==0.30.0", # ASGI server
  "pydantic-settings>=2.0.0",  # Settings management
  "fastmcp>=0.2.0",           # MCP server framework
  "httpx>=0.27.0",            # Async HTTP client
]
```

---

## Development

### Running in Development Mode

```bash
# With auto-reload
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# With debug logging
uv run uvicorn src.main:app --log-level debug
```

### Project Structure

```
apps/be/
├── src/
│   ├── main.py              # Entry point
│   ├── api/                 # API routes
│   ├── core/                # Configuration
│   └── mcp/                 # MCP server
├── examples/                # Usage examples
├── pyproject.toml          # Dependencies
└── README.md               # This file
```

### Adding New API Endpoints

1. Create a new file in `src/api/routes/`
2. Define your router and endpoints
3. Include the router in `src/api/api_routes.py`

**Example:**

```python
# src/api/routes/users.py
from fastapi import APIRouter

router = APIRouter(prefix="/api/users", tags=["users"])

@router.get("/")
async def get_users():
    return {"users": []}

# src/api/api_routes.py
from src.api.routes.users import router as users_router
router.include_router(users_router)
```

### Adding New MCP Tools

Simply add to `src/mcp/server.py`:

```python
@mcp.tool()
async def your_new_tool(param: str) -> dict:
    """Description of your tool."""
    return {"result": param}
```

---

## Deployment

### Production Deployment

#### Option 1: Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY apps/be /app

# Install dependencies
RUN pip install uv
RUN uv sync

# Run server
CMD ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Option 2: Direct Deployment

```bash
# Install dependencies
uv sync

# Run with production settings
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Environment Variables

```bash
# .env file
APP_NAME="Conversify API"
APP_VERSION="0.1.0"
DEBUG=false
HOST="0.0.0.0"
PORT=8000
CORS_ORIGINS='["https://yourdomain.com"]'
```

### Health Checks

```bash
# For load balancers / monitoring
curl http://localhost:8000/health
```

---

## Troubleshooting

### Issue: Server won't start

**Solution:**
```bash
# Check dependencies
uv pip list

# Reinstall
uv sync --reinstall

# Check for port conflicts
lsof -i :8000
```

### Issue: MCP server not starting

**Solution:**
```bash
# Check logs for errors
uv run uvicorn src.main:app --log-level debug

# Verify fastmcp is installed
uv pip list | grep fastmcp
```

### Issue: Import errors

**Solution:**
```bash
# Ensure you're in correct directory
cd apps/be

# Verify Python path
python -c "import sys; print(sys.path)"
```

### Issue: MCP tool not found

**Solution:**
```python
# Verify decorator has parentheses
@mcp.tool()  # ✅ Correct
@mcp.tool    # ❌ Wrong

# Ensure tool is defined BEFORE wrapper creation
@mcp.tool()
async def my_tool(): pass

# Must come BEFORE this:
mcp_server = MCPServerWrapper(mcp)
```

### Issue: Type validation errors

**Solution:**
Ensure parameters match type hints in tool definition:

```python
@mcp.tool()
async def process(data: dict) -> str:
    ...

# Client must send: {"data": {...}}
# Not: {"data": "string"}  # Will fail validation
```

---

## Performance

### Characteristics

- **Async/await**: Non-blocking I/O throughout
- **Background tasks**: MCP doesn't block HTTP
- **Connection pooling**: httpx reuses connections
- **Single event loop**: Minimal resource usage

### Scalability

- **Horizontal**: Deploy multiple instances behind load balancer
- **Vertical**: Async design handles many concurrent requests
- **Resource efficient**: Single event loop, minimal threads

---

## Security

### Current Protections

- ✅ CORS configured (specific origins)
- ✅ Type validation (Pydantic)
- ✅ Timeout on external requests (30s)
- ✅ Error messages don't leak internals

### Recommended Enhancements

- 🔲 Authentication/Authorization (JWT tokens)
- 🔲 Rate limiting (per IP/user)
- 🔲 Request size limits
- 🔲 API key validation
- 🔲 HTTPS enforcement
- 🔲 Input sanitization

---

## Resources

### Documentation

- **FASTMCP_GUIDE.md** - Detailed FastMCP guide
- **ARCHITECTURE.md** - Complete system architecture
- **examples/** - Working code examples

### External Links

- [FastMCP GitHub](https://github.com/jlowin/fastmcp)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [uvicorn Documentation](https://www.uvicorn.org/)

---

## Summary

The Conversify backend is a **production-ready, modern architecture** featuring:

✅ Dual servers (FastAPI HTTP + FastMCP)  
✅ Type-safe with full validation  
✅ 70-84% less boilerplate with FastMCP  
✅ Async/await throughout  
✅ Auto-generated API documentation  
✅ Easy to extend and maintain  
✅ Production-ready with graceful lifecycle  

**Key Innovation**: Seamless integration of FastMCP with FastAPI, enabling AI assistants to interact via Model Context Protocol while maintaining a standard REST API for web clients.

---

**Need help?** Check the troubleshooting section or review the examples in `/examples`.
