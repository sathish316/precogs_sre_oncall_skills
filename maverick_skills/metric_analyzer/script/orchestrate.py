#!/usr/bin/env python3
"""
Metric Analyzer CLI - Single entry point for all metric analysis operations
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
import traceback

import typer
from typing_extensions import Annotated

# Import core functions from other modules
from search_metrics import search_metrics
from generate_promql import generate_promql
from query_metrics import query_metrics as query_metrics_impl
from mcp_helper import MCPClient
from pandas_anomaly import load_timeseries_csv, analyze_metric, format_output, save_output, merge_with_existing

app = typer.Typer(help="Metric Analyzer - Search, analyze, and query Prometheus metrics")


def generate_semantic_query(problem_description: str, max_length: int = 200) -> str:
    """Generate or truncate semantic query from problem description"""
    if len(problem_description) <= max_length:
        return problem_description

    truncated = problem_description[:max_length]
    last_period = truncated.rfind('.')
    if last_period > max_length // 2:
        return truncated[:last_period + 1]

    return truncated + "..."


async def orchestrate(problem_description: str, namespace: str, semantic_query: str = None,
                     time_range: str = "1h", max_metrics: int = 5, output_dir: Path = None):
    """Orchestrate complete metrics analysis workflow"""

    print(f"Problem: {problem_description}", file=sys.stderr)

    # Setup output directory
    if not output_dir:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path(f"/tmp/metrics_analysis_{timestamp}")

    metrics_dir = output_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "metrics_analysis.json"

    # Determine semantic query
    if not semantic_query:
        semantic_query = generate_semantic_query(problem_description)

    print(f"Semantic query: {semantic_query}", file=sys.stderr)

    # Initialize MCP client once for the entire workflow (connects to all servers)
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Initializing MCP client", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

    mcp_client = MCPClient()
    await mcp_client.init()
    print(f"✓ Connected to MCP servers", file=sys.stderr)

    try:
        # Step 1: Search for relevant metrics
        print(f"\n{'='*60}", file=sys.stderr)
        print(f"Step 1: Searching for relevant metrics", file=sys.stderr)
        print(f"{'='*60}", file=sys.stderr)

        metrics = await search_metrics(semantic_query, namespace, max_metrics, mcp_client=mcp_client)

        if not metrics:
            print("ERROR: No metrics found", file=sys.stderr)
            sys.exit(1)

        print(f"\nFound {len(metrics)} metrics to analyze:", file=sys.stderr)
        for i, metric in enumerate(metrics, 1):
            print(f"  {i}. {metric}", file=sys.stderr)

        # Step 2: Query and save metrics to CSV
        print(f"\n{'='*60}", file=sys.stderr)
        print(f"Step 2: Querying metrics from Prometheus", file=sys.stderr)
        print(f"{'='*60}", file=sys.stderr)

        query_results = await query_metrics_impl(
            metrics, namespace, time_range, metrics_dir,
            mcp_client=mcp_client
        )

        csv_files = query_results.get("csv_files", [])
        if not csv_files:
            print("ERROR: No CSV files generated", file=sys.stderr)
            sys.exit(1)

        print(f"\nGenerated {len(csv_files)} CSV files", file=sys.stderr)

        # Step 3: Analyze each CSV file for anomalies
        print(f"\n{'='*60}", file=sys.stderr)
        print(f"Step 3: Analyzing metrics for anomalies", file=sys.stderr)
        print(f"{'='*60}", file=sys.stderr)

        analysis_results = {}
        for i, csv_file in enumerate(csv_files, 1):
            csv_path = Path(csv_file)
            metric_name = csv_path.stem

            print(f"\n[{i}/{len(csv_files)}] Analyzing: {metric_name}", file=sys.stderr)

            try:
                df = load_timeseries_csv(str(csv_path))
                result = analyze_metric(df, metric_name, iqr_multiplier=1.5)

                # Format and merge results
                formatted = format_output(result, output_format="spec")
                if "metrics_analysis" in formatted:
                    analysis_results.update(formatted["metrics_analysis"])

                print(f"  {result.summary}", file=sys.stderr)

            except Exception as e:
                print(f"  Warning: Analysis failed for {metric_name}: {e}", file=sys.stderr)
                continue

        # Save analysis results
        if analysis_results:
            final_output = {"metrics_analysis": analysis_results}
            save_output(final_output, str(output_file))

        # Step 4: Display summary
        print(f"\n{'='*60}", file=sys.stderr)
        print(f"METRICS ANALYSIS COMPLETE", file=sys.stderr)
        print(f"{'='*60}", file=sys.stderr)
        print(f"\nResults saved to: {output_file}", file=sys.stderr)

        if output_file.exists():
            with open(output_file, 'r') as f:
                analysis = json.load(f)

            metrics_count = len(analysis.get("metrics_analysis", {}))
            print(f"Analyzed {metrics_count} metrics", file=sys.stderr)

            # Output to stdout
            print(json.dumps(analysis, indent=2))

        print(f"\nMetrics CSV files: {metrics_dir}", file=sys.stderr)
        print(f"Analysis JSON: {output_file}", file=sys.stderr)

    finally:
        # Cleanup MCP client
        await mcp_client.close()


@app.command(name="full-analysis")
def run_orchestrate(
    problem_description: Annotated[str, typer.Option("--problem-description", "-p", help="Problem description to analyze")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    semantic_query: Annotated[Optional[str], typer.Option("--semantic-query", "-s", help="Semantic query (derived from problem if not provided)")] = None,
    time_range: Annotated[str, typer.Option("--time-range", "-t", help="Time range")] = "1h",
    max_metrics: Annotated[int, typer.Option("--max-metrics", "-m", help="Max metrics to analyze")] = 5,
    output_dir: Annotated[Optional[Path], typer.Option("--output-dir", "-o", help="Output directory")] = None,
):
    """Run complete metrics analysis workflow (search + generate PromQL + query + analyze)"""
    try:
        asyncio.run(orchestrate(
            problem_description,
            namespace,
            semantic_query=semantic_query,
            time_range=time_range,
            max_metrics=max_metrics,
            output_dir=output_dir
        ))
    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="search-metrics")
def search_metrics(
    query: Annotated[str, typer.Option("--query", "-q", help="Semantic search query")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    limit: Annotated[int, typer.Option("--limit", "-l", help="Max metrics to return")] = 10,
):
    """Search for relevant metrics using Maverick MCP"""
    async def _search():
        client = MCPClient()
        await client.init()
        try:
            metrics = await search_metrics(query, namespace, limit, mcp_client=client)
            print(json.dumps(metrics, indent=2))
        finally:
            await client.close()

    try:
        asyncio.run(_search())
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="generate-promql")
def generate_promql(
    metrics: Annotated[str, typer.Option("--metrics", "-m", help="JSON array or comma-separated metric names")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    query: Annotated[Optional[str], typer.Option("--query", "-q", help="Natural language query for context")] = None,
    aggregation: Annotated[Optional[str], typer.Option("--aggregation", "-a", help="Aggregation function")] = None,
    time_window: Annotated[Optional[str], typer.Option("--time-window", "-w", help="Time window for rate/increase")] = None,
    labels: Annotated[Optional[str], typer.Option("--labels", "-l", help="Label filters as JSON")] = None,
):
    """Generate PromQL queries for metrics using Maverick MCP"""
    # Parse metrics
    try:
        metrics_list = json.loads(metrics)
    except json.JSONDecodeError:
        metrics_list = [m.strip() for m in metrics.split(',') if m.strip()]

    # Parse labels
    labels_dict = None
    if labels:
        try:
            labels_dict = json.loads(labels)
        except json.JSONDecodeError as e:
            print(f"ERROR: Invalid JSON in --labels: {e}", file=sys.stderr)
            raise typer.Exit(1)

    async def _generate():
        client = MCPClient()
        await client.init()
        try:
            promql_queries = await generate_promql(
                metrics_list, namespace,
                query=query, aggregation=aggregation,
                time_window=time_window, labels=labels_dict,
                mcp_client=client
            )
            print(json.dumps(promql_queries, indent=2))
        finally:
            await client.close()

    try:
        asyncio.run(_generate())
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="query-metrics")
def query_metrics(
    metrics: Annotated[str, typer.Option("--metrics", "-m", help="JSON array of metric names")],
    namespace: Annotated[str, typer.Option("--namespace", "-n", help="Prometheus namespace")],
    output_dir: Annotated[Path, typer.Option("--output-dir", "-o", help="Directory to save CSV files")],
    time_range: Annotated[str, typer.Option("--time-range", "-t", help="Time range")] = "1h",
    step: Annotated[str, typer.Option("--step", "-s", help="Query step interval")] = "15s",
):
    """Query metrics from Prometheus and save to CSV files"""
    try:
        metrics_list = json.loads(metrics)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in --metrics: {e}", file=sys.stderr)
        raise typer.Exit(1)

    async def _query():
        client = MCPClient()
        await client.init()
        try:
            results = await query_metrics_impl(
                metrics_list, namespace, time_range, output_dir, step,
                mcp_client=client
            )
            print(json.dumps(results, indent=2))
            if results["errors"]:
                raise typer.Exit(1)
        finally:
            await client.close()

    try:
        asyncio.run(_query())
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="analyze-anomalies")
def analyze_metrics(
    input_path: Annotated[Path, typer.Option("--input", "-i", help="Input CSV file or directory containing CSV files")],
    output_file: Annotated[Optional[Path], typer.Option("--output", "-o", help="Output JSON file path")] = None,
    iqr_multiplier: Annotated[float, typer.Option("--iqr-multiplier", help="IQR multiplier for anomaly bounds")] = 1.5,
    merge: Annotated[bool, typer.Option("--merge", help="Merge with existing output file")] = False,
):
    """Analyze time series metrics for anomalies using IQR algorithm"""
    try:
        # Handle directory or single file
        if input_path.is_dir():
            csv_files = list(input_path.glob("*.csv"))
            if not csv_files:
                print(f"ERROR: No CSV files found in {input_path}", file=sys.stderr)
                raise typer.Exit(1)
        elif input_path.is_file() and input_path.suffix == ".csv":
            csv_files = [input_path]
        else:
            print(f"ERROR: {input_path} is not a CSV file or directory", file=sys.stderr)
            raise typer.Exit(1)

        # Analyze each CSV file
        all_results = {}
        for csv_file in csv_files:
            metric_name = csv_file.stem
            print(f"\nAnalyzing: {metric_name}", file=sys.stderr)

            try:
                df = load_timeseries_csv(str(csv_file))
                result = analyze_metric(df, metric_name, iqr_multiplier)

                # Format as spec format for aggregation
                formatted = format_output(result, output_format="spec")
                if "metrics_analysis" in formatted:
                    all_results.update(formatted["metrics_analysis"])

                print(f"  {result.summary}", file=sys.stderr)

            except Exception as e:
                print(f"  ERROR: Failed to analyze {metric_name}: {e}", file=sys.stderr)
                continue

        # Prepare final output
        final_output = {"metrics_analysis": all_results}

        # Handle merge if requested
        if merge and output_file and output_file.exists():
            final_output = merge_with_existing(final_output, str(output_file))

        # Output results
        if output_file:
            save_output(final_output, str(output_file))
            print(f"\n✓ Analysis saved to: {output_file}", file=sys.stderr)
            print(f"✓ Analyzed {len(all_results)} metrics", file=sys.stderr)
        else:
            print(json.dumps(final_output, indent=2))

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
