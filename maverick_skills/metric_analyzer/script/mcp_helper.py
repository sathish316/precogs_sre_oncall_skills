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

        # Extract text from result - prioritize content over data
        # Content contains the actual metric data as TextContent objects
        if hasattr(result, 'content') and result.content:
            # Collect all text content
            texts = []
            for content in result.content:
                if hasattr(content, 'text'):
                    texts.append(content.text)

            # If we have text content, combine them into a JSON array
            if texts:
                # Each text is a JSON object, combine into array
                if len(texts) == 1:
                    # Single item - return as-is if it's already valid JSON
                    return texts[0]
                else:
                    # Multiple items - wrap in array
                    return '[' + ','.join(texts) + ']'

        # Fallback to data attribute
        if hasattr(result, 'data') and result.data:
            # Check if data is a FastMCP output object with result attribute
            if hasattr(result.data, 'result'):
                data_obj = result.data
                # Convert to JSON-serializable format
                if isinstance(data_obj.result, (list, dict)):
                    try:
                        # Try to use model_dump if available (Pydantic models)
                        if hasattr(data_obj, 'model_dump'):
                            return json.dumps(data_obj.model_dump()['result'])
                        # Try to serialize each item
                        serialized = []
                        for item in data_obj.result:
                            if hasattr(item, 'model_dump'):
                                serialized.append(item.model_dump())
                            elif hasattr(item, '__dict__'):
                                serialized.append(item.__dict__)
                            else:
                                serialized.append(item)
                        return json.dumps(serialized)
                    except Exception:
                        pass
            # If data is a simple type, return it
            if isinstance(result.data, (str, int, float, bool, list, dict)):
                return result.data if isinstance(result.data, str) else json.dumps(result.data)

        if hasattr(result, 'content') and result.content:
            for content in result.content:
                if hasattr(content, 'text'):
                    return content.text

        # Handle FastMCP output objects (e.g., search_relevant_metricsOutput)
        if hasattr(result, 'result'):
            # Check if the result attribute is a list or dict
            if isinstance(result.result, (list, dict)):
                # Convert to JSON-serializable format
                try:
                    # Try to use model_dump if available (Pydantic models)
                    if hasattr(result, 'model_dump'):
                        return json.dumps(result.model_dump()['result'])
                    # Try to serialize directly
                    serialized = []
                    for item in result.result:
                        if hasattr(item, 'model_dump'):
                            serialized.append(item.model_dump())
                        elif hasattr(item, '__dict__'):
                            serialized.append(item.__dict__)
                        else:
                            serialized.append(item)
                    return json.dumps(serialized)
                except Exception:
                    pass
            return json.dumps(result.result)

        # Handle case where result is a complex object - convert to JSON string
        try:
            # Try to serialize the result to JSON
            return json.dumps(result)
        except (TypeError, ValueError):
            # If that fails, convert to string
            return str(result)

    async def close(self):
        """Close is handled by FastMCP context manager"""
        pass
