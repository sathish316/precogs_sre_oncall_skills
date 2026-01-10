"""
Generate PromQL queries for metrics using Maverick MCP
Core function for PromQL generation - use orchestrate.py CLI for command-line access
"""

import sys
from mcp_helper import MCPClient


async def generate_promql(metrics: list[str], namespace: str,
                         query: str = None, aggregation: str = None,
                         time_window: str = None, labels: dict = None,
                         mcp_client: MCPClient = None) -> dict[str, str]:
    """
    Generate PromQL queries for given metrics

    Args:
        metrics: List of metric names
        namespace: Prometheus namespace
        query: Natural language query for context
        aggregation: Aggregation function
        time_window: Time window for rate/increase
        labels: Label filters
        mcp_client: Initialized MCP client instance

    Returns:
        Dict mapping metric names to PromQL queries
    """
    results = {}

    for i, metric_name in enumerate(metrics, 1):
        print(f"\n[{i}/{len(metrics)}] Generating PromQL for: {metric_name}", file=sys.stderr)

        # Build arguments
        tool_args = {"metric": metric_name, "namespace": namespace}
        if query:
            tool_args["query"] = query
        if aggregation:
            tool_args["aggregation"] = aggregation
        if time_window:
            tool_args["time_window"] = time_window
        if labels:
            tool_args["labels"] = labels

        try:
            # Call PromQL generation tool (pattern matches "promql" in tool name)
            result_text = await mcp_client.call_tool("promql", **tool_args)
            promql = result_text.strip() if result_text else metric_name
            results[metric_name] = promql
            print(f"  PromQL: {promql}", file=sys.stderr)

        except Exception as e:
            print(f"  Error: {e}, using metric name as-is", file=sys.stderr)
            results[metric_name] = metric_name

    return results
