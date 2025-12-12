"""Utility functions for MCP tool registration."""
from typing import Optional
from pathlib import Path
import httpx
import sys
from mcp import ClientSession
from src.core.config import settings
from src.core.mcp_server import mcp
from mcp.client.sse import sse_client
from src.util.storage import save_tool_config as save_config, load_all_tool_configs
from langchain_mcp_adapters.tools import convert_mcp_tool_to_langchain_tool


# Directory to store tool configurations (for backwards compatibility check)
TOOLS_CONFIG_DIR = Path(__file__).parent.parent.parent / "tools_config"


# Store registered tools metadata
registered_tools = {}


from contextlib import asynccontextmanager

@asynccontextmanager
async def load_mcp_tools_from_server(url: str):
    """
    Connect to an MCP server and load tools.
    
    Args:
        url: MCP server URL
        
    Returns:
        tuple: (session, tools)
    """
    async with sse_client(url) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            
            # Get tools
            from langchain_mcp_adapters.tools import load_mcp_tools
            tools = await load_mcp_tools(session)
            
            yield session, tools


def register_mcp_tool(name: str, description: str, tool_func):
    """
    Register a tool with MCP server - that's it!
    
    Args:
        name: Tool name
        description: Tool description  
        tool_func: Async function with explicit parameters
    """
    # Register with MCP using the tool decorator
    registered_tool = mcp.tool(name=name, description=description)(tool_func)
    # Use stderr for logging to avoid interfering with MCP stdio protocol if ever used
    import sys
    print(f"✓ Registered MCP tool: {name}", file=sys.stderr)
    return registered_tool


async def call_api(url: str, method: str, body: Optional[dict] = None) -> dict:
    """
    Generic API caller - does one thing: makes HTTP requests.
    
    Args:
        url: Full URL (already with path/query params substituted)
        method: HTTP method
        body: Request body (optional)
        
    Returns:
        Response dict with status_code and data
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.request(method=method.upper(), url=url, json=body)
            
            try:
                return {"status_code": response.status_code, "data": response.json()}
            except:
                return {"status_code": response.status_code, "data": response.text}
        
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}", "status_code": 500}


def create_dynamic_tool(
    method: str,
    url_template: str,
    path_params: list[str],
    query_params: list[str],
    body_schema: dict
):
    """
    Create a dynamic tool function with explicit parameters.
    
    The tool's job: format URL and body, then call the generic call_api().
    """
    # Map JSON Schema types to Python types
    type_mapping = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool,
        "object": dict,
        "array": list,
    }
    
    # Build parameter list for function signature
    params = []
    annotations = {}
    
    # Path params (required)
    for param in path_params:
        params.append(f"{param}: str")
        annotations[param] = str
    
    # Query params (optional)
    for param in query_params or []:
        params.append(f"{param}: Optional[str] = None")
        annotations[param] = Optional[str]
    
    # Body params
    if body_schema:
        for key, value in body_schema.items():
            param_type = value.get("type", "string")
            py_type = type_mapping.get(param_type, str)
            
            if value.get("required"):
                params.append(f"{key}: {py_type.__name__}")
                annotations[key] = py_type
            else:
                params.append(f"{key}: Optional[{py_type.__name__}] = None")
                annotations[key] = Optional[py_type]
    
    # Generate function code dynamically
    params_str = ", ".join(params) if params else ""
    func_code = f"""
async def dynamic_tool({params_str}):
    # Capture arguments immediately
    _args = locals().copy()

    # Build URL
    _url = url_template
    for _param in path_params:
        _url = _url.replace('{{' + _param + '}}', str(_args[_param]))
    
    # Add query params
    _query_str = ""
    _query_parts = []
    for _param in query_params:
        if _args.get(_param):
            _query_parts.append(f"{{_param}}={{_args[_param]}}")
    if _query_parts:
        _query_str = "?" + "&".join(_query_parts)
    _url += _query_str
    
    # Build body
    _body = None
    if body_schema:
        _body = {{}}
        for _key in body_schema.keys():
            if _args.get(_key) is not None:
                _body[_key] = _args[_key]
    
    # Call API
    return await call_api(_url, method, _body)
"""
    
    # Execute the generated code
    local_vars = {
        "call_api": call_api,
        "Optional": Optional,
        "url_template": url_template,
        "method": method,
        "path_params": path_params,
        "query_params": query_params or [],
        "body_schema": body_schema,
        **type_mapping
    }
    exec(func_code, local_vars)
    tool_func = local_vars["dynamic_tool"]
    
    # Set type annotations
    annotations['return'] = dict
    tool_func.__annotations__ = annotations
    
    return tool_func


def save_tool_config(tool_def: dict):
    """Save tool configuration using storage utility."""
    result = save_config(tool_def)
    if result:
        print(f"✓ Saved tool config for '{tool_def['name']}'", file=sys.stderr)
    else:
        print(f"✗ Failed to save tool config for '{tool_def['name']}'", file=sys.stderr)


def load_startup_tools():
    """Load all saved tool configurations on server startup."""
    if not TOOLS_CONFIG_DIR.exists():
        print("No tools_config directory found, skipping startup load.", file=sys.stderr)
        return

    print("Loading startup tools...", file=sys.stderr)
    
    tools = load_all_tool_configs()
    count = 0
    
    for tool_def in tools:
        try:
            # Register the tool logic
            tool_func = register_api_logic(
                name=tool_def["name"],
                description=tool_def["description"],
                method=tool_def["method"],
                url_template=tool_def["url_template"],
                path_params=tool_def["path_params"],
                query_params=tool_def["query_params"],
                body_schema=tool_def["body_schema"]
            )
            
            # Register with MCP
            register_mcp_tool(tool_def["name"], tool_def["description"], tool_func)
            count += 1
        except Exception as e:
            print(f"✗ Failed to load tool '{tool_def.get('name', 'unknown')}': {e}", file=sys.stderr)
    
    print(f"✓ Loaded {count} tools from disk", file=sys.stderr)

def register_api_logic(
    name: str,
    description: str,
    method: str,
    url_template: str,
    path_params: list[str],
    query_params: list[str],
    body_schema: dict
):
    """
    Create a tool function for API calling.
    
    Returns:
        The tool function (with explicit parameters and type annotations)
    """
    # Create the dynamic tool function
    tool_func = create_dynamic_tool(
        method=method,
        url_template=url_template,
        path_params=path_params,
        query_params=query_params,
        body_schema=body_schema
    )
    
    return tool_func
