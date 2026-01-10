"""
Generate PromQL and query metrics using Maverick MCP (PromQL generation) and Prometheus MCP (execution)
Core function for metric queries - use orchestrate.py CLI for command-line access
"""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from mcp_helper import MCPClient


def parse_time_range(time_range_str: str) -> tuple[str, str]:
    """Parse time range string and return RFC3339 start and end times"""
    end_time = datetime.now(timezone.utc)

    if time_range_str.endswith('h'):
        start_time = end_time - timedelta(hours=int(time_range_str[:-1]))
    elif time_range_str.endswith('d'):
        start_time = end_time - timedelta(days=int(time_range_str[:-1]))
    elif time_range_str.endswith('m'):
        start_time = end_time - timedelta(minutes=int(time_range_str[:-1]))
    else:
        raise ValueError(f"Invalid time range: {time_range_str}. Use '1h', '24h', '7d', '30m'")

    return start_time.isoformat().replace('+00:00', 'Z'), end_time.isoformat().replace('+00:00', 'Z')


def prometheus_to_csv(result_text: str, csv_path: Path) -> int:
    """Convert Prometheus result to CSV format"""
    data = json.loads(result_text)
    results = data.get('data', {}).get('result', data.get('result', []))

    if not results:
        return 0

    values = results[0].get('values', [])
    if not values:
        return 0

    csv_path.parent.mkdir(parents=True, exist_ok=True)

    with open(csv_path, 'w') as f:
        f.write("timestamp,value\n")
        for timestamp, value in values:
            dt = datetime.fromtimestamp(float(timestamp), timezone.utc)
            rfc3339 = dt.isoformat().replace('+00:00', 'Z')
            f.write(f"{rfc3339},{value}\n")

    return len(values)


async def generate_and_query_metrics(metrics: list[str], namespace: str, time_range: str,
                                     output_dir: Path, step: str = "1m",
                                     mcp_client: MCPClient = None):
    """
    Generate PromQL and query metrics using Maverick (PromQL gen) and Prometheus (execution)

    Args:
        metrics: List of metric names
        namespace: Prometheus namespace
        time_range: Time range string
        output_dir: Directory to save CSV files
        step: Query step interval
        mcp_client: Initialized MCP client instance (connected to all servers)

    Returns:
        Dict with metrics_processed, csv_files, and errors
    """
    start_time, end_time = parse_time_range(time_range)
    print(f"Time range: {start_time} to {end_time}", file=sys.stderr)

    results = {"metrics_processed": [], "csv_files": [], "errors": []}

    for i, metric_name in enumerate(metrics, 1):
        print(f"\n[{i}/{len(metrics)}] Processing: {metric_name}", file=sys.stderr)

        try:
            # Generate PromQL using Maverick MCP
            try:
                # Build metrics_query_intent JSON
                intent = {
                    "namespace": namespace,
                    "metric_name": metric_name,
                    "description": f"Query {metric_name}"
                }
                metrics_query_intent = json.dumps(intent)
                result_text = await mcp_client.call_tool("maverick_construct_promql_query", metrics_query_intent=metrics_query_intent)

                # Parse the JSON response and extract the query field
                if result_text:
                    result_json = json.loads(result_text)
                    if isinstance(result_json, dict) and "query" in result_json:
                        promql = result_json["query"]
                    else:
                        promql = result_text.strip()
                else:
                    promql = metric_name
            except:
                promql = metric_name

            print(f"  PromQL: {promql}", file=sys.stderr)

            # Execute query using Prometheus MCP
            result_text = await mcp_client.call_tool(
                "prometheus_prometheus_query_range",
                query=promql,
                start=start_time,
                end=end_time,
                step=step
            )

            # Save CSV
            csv_path = output_dir / f"{metric_name}.csv"
            num_points = prometheus_to_csv(result_text, csv_path)
            print(f"  Saved {num_points} points to: {csv_path}", file=sys.stderr)

            results["metrics_processed"].append(metric_name)
            results["csv_files"].append(str(csv_path))

        except Exception as e:
            error_msg = f"Failed to process {metric_name}: {e}"
            print(f"  ERROR: {error_msg}", file=sys.stderr)
            results["errors"].append(error_msg)

    return results
