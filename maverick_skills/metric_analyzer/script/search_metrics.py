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
    # Construct problem_json as expected by maverick_search_relevant_metrics
    problem_json = json.dumps({
        "description": query,
        "namespace": namespace
    })

    # Call search tool with correct parameter format
    result_text = await mcp_client.call_tool(
        "maverick_search_relevant_metrics",
        problem_json=problem_json,
        limit=limit
    )

    # Parse result - the MCP tool returns a list of metric objects with metadata
    metrics = []
    try:
        # If result_text is already a dict or list, use it directly
        if isinstance(result_text, (dict, list)):
            data = result_text
        else:
            data = json.loads(result_text)
        if isinstance(data, list):
            # Extract metric names from the list of metric objects
            # Each object has: metric_name, similarity_score, description, etc.
            for item in data:
                if isinstance(item, dict) and 'metric_name' in item:
                    metrics.append(item['metric_name'])
                elif isinstance(item, str):
                    metrics.append(item)
        elif isinstance(data, dict):
            # Handle dict response format
            results = data.get('metrics', data.get('results', []))
            for item in results:
                if isinstance(item, dict) and 'metric_name' in item:
                    metrics.append(item['metric_name'])
                elif isinstance(item, str):
                    metrics.append(item)
    except json.JSONDecodeError:
        # Fallback to plain text parsing
        metrics = [line.strip() for line in result_text.strip().split('\n')
                  if line.strip() and not line.startswith('#')]

    metrics = metrics[:limit]
    print(f"Found {len(metrics)} metrics", file=sys.stderr)
    return metrics
