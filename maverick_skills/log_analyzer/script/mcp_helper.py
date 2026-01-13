"""
Simple helper for MCP tool calls using FastMCP.
Connects to all MCP servers from mcp.json.
"""
import json
from pathlib import Path
from typing import Any

from fastmcp import Client


class MCPClient:
    """
    MCP client wrapper that connects to all servers in mcp.json.

    Usage:
        client = MCPClient()
        await client.init()
        result = await client.call_tool("search_metrics", query="...", namespace="...")
        # Or with server prefix:
        result = await client.call_tool("maverick:search_metrics", query="...", namespace="...")
    """

    def __init__(self, config_path: Path | None = None):
        self.client: Client | None = None
        self.tools: list = []

        if config_path is None:
            config_path = Path(__file__).parent / "mcp.json"

        with open(config_path, "r") as f:
            self.config = json.load(f)

        if not self.config.get("mcpServers"):
            raise ValueError("No mcpServers found in mcp.json")

    async def init(self) -> "MCPClient":
        """Initialize FastMCP client and discover tools from all servers."""
        self.client = Client(self.config)

        async with self.client as session:
            await session.ping()
            self.tools = await session.list_tools()

        return self

    def list_tools(self) -> list[str]:
        """Return list of available tool names."""
        return [tool.name for tool in self.tools]

    def print_tools(self) -> None:
        """Print all available tools with descriptions."""
        print(f"Found {len(self.tools)} tools:\n")
        for tool in self.tools:
            print(f"  - {tool.name}")
            if hasattr(tool, 'description') and tool.description:
                desc = tool.description[:80] + "..." if len(tool.description) > 80 else tool.description
                print(f"    {desc}")
            print()

    def get_tool_details(self, tool_name: str) -> dict | None:
        """Get detailed information about a specific tool including its input schema."""
        for tool in self.tools:
            if tool.name == tool_name:
                details = {
                    "name": tool.name,
                    "description": getattr(tool, 'description', None),
                    "inputSchema": getattr(tool, 'inputSchema', None),
                }
                return details
        return None

    def print_tool_details(self, tool_name: str) -> None:
        """Print detailed information about a specific tool."""
        details = self.get_tool_details(tool_name)
        if not details:
            print(f"Tool '{tool_name}' not found")
            return

        print(f"Tool: {details['name']}")
        print(f"\nDescription:\n  {details['description']}")
        print(f"\nInput Schema:")
        print(json.dumps(details['inputSchema'], indent=2))

    async def call_tool(self, tool_name: str, **kwargs) -> str:
        """
        Call a tool by name.

        Args:
            tool_name: Tool name (e.g., "search_metrics") or with server prefix
                       (e.g., "maverick:search_metrics")
            **kwargs: Tool arguments

        Returns:
            Tool result content as JSON string
        """
        if not self.client:
            raise RuntimeError("Client not initialized. Call init() first.")

        # resolved_name = self._resolve_tool_name(tool_name)

        async with self.client as session:
            result = await session.call_tool(tool_name, kwargs)

        return self._extract_result(result)

    # def _resolve_tool_name(self, tool_name: str) -> str:
    #     """Resolve a tool name to its full qualified name."""
    #     tool_names = {tool.name for tool in self.tools}

    #     if tool_name in tool_names:
    #         return tool_name

    #     if ":" in tool_name:
    #         server_name, base_name = tool_name.split(":", 1)
    #         prefix = f"{server_name}:"
    #         matches = [
    #             name for name in tool_names
    #             if name.startswith(prefix) and base_name.lower() in name.lower()
    #         ]
    #     else:
    #         matches = [
    #             name for name in tool_names
    #             if tool_name.lower() in name.lower()
    #         ]

    #     if not matches:
    #         raise ValueError(
    #             f"No tool matching '{tool_name}' found. Available: {sorted(tool_names)}"
    #         )
    #     if len(matches) > 1:
    #         raise ValueError(
    #             f"Multiple tools match '{tool_name}': {sorted(matches)}. "
    #             f"Please be more specific or use server:tool format."
    #         )

    #     return matches[0]

    def _extract_result(self, result: Any) -> str:
        """Extract and serialize the result to a JSON string."""
        # Try content attribute first (TextContent objects)
        if hasattr(result, "content") and result.content:
            texts = [
                content.text for content in result.content
                if hasattr(content, "text")
            ]
            if texts:
                return texts[0] if len(texts) == 1 else "[" + ",".join(texts) + "]"

        # # Try data attribute
        # if hasattr(result, "data") and result.data:
        #     return self._serialize_value(result.data)

        # # Try result attribute (FastMCP output objects)
        # if hasattr(result, "result"):
        #     return self._serialize_value(result)

        return self._serialize_value(result)

    def _serialize_value(self, value: Any) -> str:
        """Serialize a value to JSON string, handling Pydantic models."""
        # Handle objects with result attribute
        if hasattr(value, "result"):
            inner = value.result
            if hasattr(value, "model_dump"):
                return json.dumps(value.model_dump()["result"])
            if isinstance(inner, (list, dict)):
                return json.dumps(self._serialize_items(inner))
            return json.dumps(inner)

        # Handle simple types
        if isinstance(value, str):
            return value
        if isinstance(value, (int, float, bool, list, dict)):
            return json.dumps(value)

        # Try JSON serialization
        try:
            return json.dumps(value)
        except (TypeError, ValueError):
            return str(value)

    def _serialize_items(self, items: list | dict) -> list | dict:
        """Serialize a list or dict, handling Pydantic models within."""
        if isinstance(items, dict):
            return items

        serialized = []
        for item in items:
            if hasattr(item, "model_dump"):
                serialized.append(item.model_dump())
            elif hasattr(item, "__dict__"):
                serialized.append(item.__dict__)
            else:
                serialized.append(item)
        return serialized

    async def close(self) -> None:
        """Close is handled by FastMCP context manager."""
        pass
