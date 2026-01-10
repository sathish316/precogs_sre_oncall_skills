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
        query: Natural language query for context (description of what to query)
        aggregation: Aggregation function (e.g., "rate", "sum", "avg")
        time_window: Time window for rate/increase (e.g., "1m", "5m", "1h")
        labels: Label filters as key-value pairs
        mcp_client: Initialized MCP client instance

    Returns:
        Dict mapping metric names to PromQL queries
    """
    import json
    results = {}

    for i, metric_name in enumerate(metrics, 1):
        print(f"\n[{i}/{len(metrics)}] Generating PromQL for: {metric_name}", file=sys.stderr)

        # Build metrics_query_intent JSON
        intent = {
            "namespace": namespace,
            "metric_name": metric_name
        }

        # Add description - use query if provided, otherwise create default
        if query:
            intent["description"] = query
        else:
            intent["description"] = f"Query {metric_name}"

        # Add optional fields
        if aggregation:
            intent["aggregation"] = aggregation
        if time_window:
            intent["window"] = time_window
        if labels:
            intent["filters"] = labels

        try:
            # Call PromQL generation tool with JSON string
            metrics_query_intent = json.dumps(intent)
            result_text = await mcp_client.call_tool("maverick_construct_promql_query", metrics_query_intent=metrics_query_intent)
            promql = result_text.strip() if result_text else metric_name
            results[metric_name] = promql
            print(f"  PromQL: {promql}", file=sys.stderr)

        except Exception as e:
            print(f"  Error: {e}, using metric name as-is", file=sys.stderr)
            results[metric_name] = metric_name

    return results
