#!/usr/bin/env python3
"""
Metric Analyzer CLI - Single entry point for all metric analysis operations
"""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import typer
from typing_extensions import Annotated

from mcp_helper import MCPClient
from pandas_anomaly import load_timeseries_csv, analyze_metric, format_output, save_output

app = typer.Typer(help="Metric Analyzer - Search, analyze, and query Prometheus metrics")


# =============================================================================
# Business Logic Functions
# =============================================================================

async def search_metrics(query: str, namespace: str, limit: int, mcp_client: MCPClient) -> list:
    """Search for relevant metrics using Maverick MCP."""
    problem_json = json.dumps({"description": query, "namespace": namespace})

    result_text = await mcp_client.call_tool(
        "maverick_search_relevant_metrics",
        problem_json=problem_json,
        limit=limit
    )

    metrics = []
    if isinstance(result_text, list):
        metrics = result_text[:limit]
    elif isinstance(result_text, str) and result_text.strip():
        try:
            parsed = json.loads(result_text)
            metrics = parsed[:limit] if isinstance(parsed, list) else []
        except json.JSONDecodeError as e:
            print(f"Failed to parse response: {e}", file=sys.stderr)

    print(f"Found {len(metrics)} metrics", file=sys.stderr)
    return metrics


async def generate_promql(metric_name: str, namespace: str, service: str, intent_description: str, mcp_client: MCPClient,
                          meter_type: str = None, spring_micrometer_transform: bool = False) -> str:
    """Generate PromQL query for a metric using Maverick MCP."""
    intent = {
        "namespace": namespace,
        "metric_name": metric_name,
        "service": service,
        "description": intent_description,
        "query_opts": {
            "spring_micrometer_transform": spring_micrometer_transform
        }
    }
    if meter_type:
        intent["meter_type"] = meter_type

    result_text = await mcp_client.call_tool(
        "maverick_construct_promql_query",
        intent=intent
    )

    if result_text:
        result_json = json.loads(result_text)
        if isinstance(result_json, dict) and "query" in result_json:
            return result_json["query"]
        return result_text.strip()
    return metric_name


async def query_prometheus(promql: str, step: str, mcp_client: MCPClient) -> dict:
    """Execute PromQL query against Prometheus."""
    # Calculate start and end times in RFC3339 format (defaults to 1h range)
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(hours=1)

    start_rfc3339 = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')
    end_rfc3339 = end_time.strftime('%Y-%m-%dT%H:%M:%SZ')

    result_text = await mcp_client.call_tool(
        "prometheus_prometheus_query_range",
        query=promql,
        start=start_rfc3339,
        end=end_rfc3339,
        step=step
    )

    return json.loads(result_text) if isinstance(result_text, str) else result_text


def prometheus_to_csv(data: dict, csv_path: Path) -> int:
    """Convert Prometheus result to CSV format."""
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


# =============================================================================
# CLI Commands
# =============================================================================

@app.command(name="search-metrics")
def search_metrics_cmd(
    problem_description: Annotated[str, typer.Option("--problem-description", "-p", help="Problem description to search relevant metrics")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    limit: Annotated[int, typer.Option("--limit", "-l", help="Max metrics to return")] = 5,
):
    """Search for relevant metrics using semantic search."""
    async def _run():
        client = MCPClient()
        await client.init()
        try:
            return await search_metrics(problem_description, namespace, limit, mcp_client=client)
        finally:
            await client.close()

    try:
        result = asyncio.run(_run())
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="generate-query")
def generate_query_cmd(
    problem_description: Annotated[str, typer.Option("--problem-description", "-p", help="Problem description")],
    intent_description: Annotated[str, typer.Option("--intent-description", "-i", help="Query intent description")],
    metric_name: Annotated[str, typer.Option("--metric-name", "-m", help="Metric name")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    service: Annotated[str, typer.Option("--service", "-s", help="Service name to filter metrics")],
    meter_type: Annotated[Optional[str], typer.Option("--meter-type", "-t", help="Meter type from search-metrics (counter, gauge, etc.)")] = None,
    spring_micrometer_transform: Annotated[bool, typer.Option("--spring-micrometer-transform", help="Apply Spring Micrometer metric transformations")] = False,
):
    """Generate PromQL query for a given metric."""
    async def _run():
        client = MCPClient()
        await client.init()
        try:
            return await generate_promql(metric_name, namespace, service, intent_description, client, meter_type=meter_type, spring_micrometer_transform=spring_micrometer_transform)
        finally:
            await client.close()

    try:
        result = asyncio.run(_run())
        print(json.dumps({"query": result}, indent=2))
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="query-metrics")
def query_metrics_cmd(
    problem_alias: Annotated[str, typer.Option("--problem-alias", "-a", help="Problem alias for file naming")],
    metric_name: Annotated[str, typer.Option("--metric-name", "-m", help="Metric name")],
    metric_expression: Annotated[str, typer.Option("--metric-expression", "-e", help="PromQL expression to execute")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    step: Annotated[str, typer.Option("--step", "-s", help="Query step interval")] = "1m",
):
    """Execute PromQL query and save results to CSV."""
    async def _run():
        client = MCPClient()
        await client.init()
        try:
            return await query_prometheus(metric_expression, step, client)
        finally:
            await client.close()

    try:
        data = asyncio.run(_run())
        output_dir = Path(os.environ.get('HOME', '/tmp')) / 'tmp'
        csv_path = output_dir / f"{problem_alias}_{metric_name}.csv"
        num_points = prometheus_to_csv(data, csv_path)
        print(json.dumps({"csv_file": str(csv_path), "points": num_points}, indent=2))
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="analyze-anomalies")
def analyze_anomalies_cmd(
    input_path: Annotated[Path, typer.Option("--input", "-i", help="Input CSV file")],
    output_file: Annotated[Optional[Path], typer.Option("--output", "-o", help="Output JSON file path")] = None,
    iqr_multiplier: Annotated[float, typer.Option("--iqr-multiplier", help="IQR multiplier for anomaly bounds")] = 1.5,
):
    """Analyze CSV file for anomalies using IQR algorithm."""
    try:
        if not input_path.is_file() or input_path.suffix != ".csv":
            print(f"ERROR: {input_path} is not a CSV file", file=sys.stderr)
            raise typer.Exit(1)

        metric_name = input_path.stem
        df = load_timeseries_csv(str(input_path))
        result = analyze_metric(df, metric_name, iqr_multiplier)
        formatted = format_output(result, output_format="spec")

        if output_file:
            save_output(formatted, str(output_file))
            print(f"Analysis saved to: {output_file}", file=sys.stderr)
        else:
            print(json.dumps(formatted, indent=2))

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
