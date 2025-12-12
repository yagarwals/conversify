"""MCP API registration endpoints."""
from typing import Optional

from fastapi import APIRouter, Body

from src.util.mcp_utils import register_api_logic, register_mcp_tool, save_tool_config
from src.util.storage import load_all_tool_configs
from src.core.mcp_server import mcp


router = APIRouter(prefix="/api/mcp", tags=["mcp"])


@router.post("/register")
async def register_api(
    name: str = Body(..., description="Tool name (must be valid Python identifier)"),
    description: str = Body(..., description="Tool description - used by LLM for selection"),
    method: str = Body("GET", description="HTTP method (GET, POST, PUT, DELETE)"),
    url_template: str = Body(..., description="API URL with optional {param} placeholders"),
    path_params: list[str] = Body(default=[], description="List of path parameter names"),
    query_params: list[str] = Body(default=[], description="List of query parameter names"),
    body_schema: Optional[dict] = Body(default=None, description="JSON schema for request body")
):
    """
    Register an external API as an MCP tool.
    
    Example:
        {
            "name": "get_user_by_id",
            "description": "Fetch user information by user ID",
            "method": "GET",
            "url_template": "https://api.example.com/users/{user_id}",
            "path_params": ["user_id"],
            "query_params": [],
            "body_schema": null
        }
    """
    # Validate tool name
    if not name.isidentifier():
        return {
            "status": "error",
            "message": f"Invalid tool name '{name}'. Must be a valid Python identifier."
        }
    
    # Create tool function with explicit parameters
    tool_func = register_api_logic(
        name=name,
        description=description,
        method=method,
        url_template=url_template,
        path_params=path_params,
        query_params=query_params,
        body_schema=body_schema
    )
    
    # Register with MCP
    register_mcp_tool(name, description, tool_func)
    
    # Save tool configuration to disk for persistence
    save_tool_config({
        "name": name,
        "description": description,
        "method": method,
        "url_template": url_template,
        "path_params": path_params,
        "query_params": query_params,
        "body_schema": body_schema
    })
    
    return {
        "status": "registered",
        "tool": name,
        "message": f"Tool '{name}' successfully registered with MCP server"
    }


@router.get("/tools")
async def list_tools():
    """List all registered MCP tools."""
    all_tools = await mcp.get_tools()
    tools = []
    
    for tool_name in all_tools.keys():
        tool = await mcp.get_tool(tool_name)
        tools.append({
            "name": tool.name,
            "description": tool.description or "No description available"
        })
    
    return {
        "tools": tools,
        "count": len(tools)
    }


@router.get("/registered")
async def list_registered_apis():
    """
    List all registered APIs from disk storage.
    
    Returns all tool configurations that have been saved to disk,
    providing a complete view of registered APIs with their full configuration.
    """
    tools = load_all_tool_configs()
    
    return {
        "apis": tools,
        "count": len(tools)
    }