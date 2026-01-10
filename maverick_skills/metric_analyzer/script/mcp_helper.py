"""
Simple helper for MCP tool calls using FastMCP
Connects to all MCP servers from mcp.json
"""
import json
from pathlib import Path
from fastmcp import Client


class MCPClient:
    """
    MCP client wrapper that connects to all servers in mcp.json

    Usage:
        client = MCPClient()
        await client.init()
        result = await client.call_tool("search_metrics", query="...", namespace="...")
        # Or with server prefix:
        result = await client.call_tool("maverick:search_metrics", query="...", namespace="...")
    """

    def __init__(self, config_path: Path = None):
        """
        Initialize MCP client for all servers in mcp.json

        Args:
            config_path: Optional path to mcp.json (defaults to script directory)
        """
        self.client = None
        self.tools = []
        self._client_context = None
        self._tools_by_server = {}

        # Load mcp.json from script directory or provided path
        if not config_path:
            script_dir = Path(__file__).parent
            config_path = script_dir / "mcp.json"

        with open(config_path, 'r') as f:
            self.config = json.load(f)

        if not self.config.get("mcpServers"):
            raise ValueError("No mcpServers found in mcp.json")

    async def init(self):
        """Initialize FastMCP client and discover tools from all servers"""
        self.client = Client(self.config)

        async with self.client as client:
            await client.ping()
            self.tools = await client.list_tools()

        # Create reusable context function
        async def client_context(func):
            async with self.client as client:
                return await func(client)

        self._client_context = client_context
        return self

    async def call_tool(self, tool_name: str, **kwargs):
        """
        Call a tool by name

        Args:
            tool_name: Tool name (e.g., "search_metrics") or with server prefix (e.g., "maverick:search_metrics")
            **kwargs: Tool arguments

        Returns:
            Tool result content as text
        """
        if not self.client:
            raise RuntimeError("Client not initialized. Call init() first.")

        # Build tool name dictionary
        tool_dict = {tool.name: tool for tool in self.tools}

        # If tool_name contains ":", split into server:tool format
        if ":" in tool_name:
            server_name, base_tool_name = tool_name.split(":", 1)
            # Try to find tool with server prefix
            full_tool_name = f"{server_name}:{base_tool_name}"
            if full_tool_name not in tool_dict:
                # Try matching by pattern
                for name in tool_dict:
                    if name.startswith(f"{server_name}:") and base_tool_name.lower() in name.lower():
                        tool_name = name
                        break
                else:
                    raise ValueError(
                        f"No tool matching '{full_tool_name}' found. "
                        f"Available: {list(tool_dict.keys())}"
                    )
            else:
                tool_name = full_tool_name
        else:
            # Try exact match first
            if tool_name not in tool_dict:
                # Try pattern matching
                matching_tools = [name for name in tool_dict if tool_name.lower() in name.lower()]
                if not matching_tools:
                    raise ValueError(
                        f"No tool matching '{tool_name}' found. "
                        f"Available: {list(tool_dict.keys())}"
                    )
                if len(matching_tools) > 1:
                    raise ValueError(
                        f"Multiple tools match '{tool_name}': {matching_tools}. "
                        f"Please be more specific or use server:tool format."
                    )
                tool_name = matching_tools[0]

        # Call tool within context
        async def execute(session):
            result = await session.call_tool(tool_name, kwargs)
            return result

        result = await self._client_context(execute)

        # Extract text from result
        if hasattr(result, 'data'):
            return result.data
        if hasattr(result, 'content') and result.content:
            for content in result.content:
                if hasattr(content, 'text'):
                    return content.text
        return None

    async def close(self):
        """Close is handled by FastMCP context manager"""
        pass
