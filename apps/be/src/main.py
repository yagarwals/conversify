"""Main FastAPI application entry point."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.api.routes.default import router as default_router
from src.api.routes.mcp_apis import router as mcp_router
from src.api.routes.agent_apis import router as agent_router
from src.core import settings
from src.core.mcp_server import mcp
from src.util.mcp_utils import load_startup_tools


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    import sys
    
    # Load persisted tools from disk
    load_startup_tools()

    print("✓ FastAPI HTTP server started on port", settings.port, file=sys.stderr)
    print(f"  - MCP endpoint: http://localhost:{settings.port}/mcp/", file=sys.stderr)
    print(f"  - REST API: http://localhost:{settings.port}/api/mcp/*", file=sys.stderr)
    yield
    # Shutdown
    print("✓ Server stopped", file=sys.stderr)


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(default_router)
app.include_router(mcp_router)
app.include_router(agent_router)

# Mount MCP server
app.mount("/mcp/", mcp.sse_app(path="/"))

# Mount static files (built frontend) if the directory exists
STATIC_DIR = Path(__file__).parent.parent / settings.static_dir
if STATIC_DIR.exists():
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")


# Debug entry point - allows running with Python debugger
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level="debug" if settings.debug else "info"
    )
