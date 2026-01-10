"""
Search for relevant metrics using Maverick MCP
Core function for metric search - use orchestrate.py CLI for command-line access
"""

import json
import sys
from mcp_helper import MCPClient


async def search_metrics(query: str, namespace: str, limit: int, mcp_client: MCPClient) -> list[str]:
    """
    Search for relevant metrics using Maverick MCP

    Args:
        query: Semantic search query
        namespace: Prometheus namespace
        limit: Max metrics to return
        mcp_client: Initialized MCP client instance

    Returns:
        List of metric names
    """
    # Call search tool (uses pattern matching to find the search tool)
    result_text = await mcp_client.call_tool(
        "search",
        query=query,
        namespace=namespace,
        limit=limit
    )

    # Parse result
    metrics = []
    try:
        data = json.loads(result_text)
        if isinstance(data, list):
            metrics = data
        elif isinstance(data, dict):
            metrics = data.get('metrics', data.get('results', []))
    except json.JSONDecodeError:
        # Plain text format
        metrics = [line.strip() for line in result_text.strip().split('\n')
                  if line.strip() and not line.startswith('#')]

    metrics = metrics[:limit]
    print(f"Found {len(metrics)} metrics", file=sys.stderr)
    return metrics
