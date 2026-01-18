#!/usr/bin/env python3
"""
Log Analyzer CLI - Generate LogQL queries and query logs from Loki
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Optional
import traceback
from datetime import datetime, timezone, timedelta

import typer
from typing_extensions import Annotated

from mcp_helper import MCPClient

app = typer.Typer(
    help="Log Analyzer - Generate LogQL queries and analyze logs from Loki"
)

# Default limit for log queries
DEFAULT_LOG_LIMIT = 20


async def generate_logql_query(
    problem_description: str, namespace: str, service: str, mcp_client: MCPClient = None
) -> str:
    """Generate LogQL query using Maverick Text2SQL MCP"""

    print(f"Generating LogQL query for: {problem_description}", file=sys.stderr)

    close_client = False
    if mcp_client is None:
        mcp_client = MCPClient()
        await mcp_client.init()
        close_client = True

    try:
        # Build the log_query_intent JSON structure
        log_query_intent = json.dumps({
            "description": problem_description,
            "service": service,
            "namespace": namespace,
            "patterns": [
                {"pattern": "error", "level": "error"},
                {"pattern": "exception", "level": "error"},
            ],
            "limit": DEFAULT_LOG_LIMIT,
        })

        # Call Maverick Text2SQL MCP to generate LogQL query
        result = await mcp_client.call_tool(
            "maverick_construct_logql_query",
            log_query_intent=log_query_intent,
        )

        # Parse the result
        result_data = json.loads(result)
        query = result_data.get("query", "")

        if not query:
            raise ValueError(f"No query generated from MCP. Response: {result_data}")

        print(f"✓ Generated LogQL query: {query}", file=sys.stderr)
        return query

    finally:
        if close_client:
            await mcp_client.close()


async def query_loki(
    query: str, limit: int = 20, mcp_client: MCPClient = None
) -> dict:
    """Execute LogQL query using Loki MCP"""

    print(f"Querying Loki with: {query}", file=sys.stderr)

    close_client = False
    if mcp_client is None:
        mcp_client = MCPClient()
        await mcp_client.init()
        close_client = True

    try:
        # Calculate start and end times in RFC3339 format (defaults to 1h range)
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(hours=1)

        start_rfc3339 = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')
        end_rfc3339 = end_time.strftime('%Y-%m-%dT%H:%M:%SZ')

        # Call Loki MCP to execute query
        result = await mcp_client.call_tool(
            "loki-mcp_loki_query", query=query, start=start_rfc3339, end=end_rfc3339, limit=limit, format="json"
        )

        # Parse the result
        # Loki response structure: {status, data: {resultType, result: [{stream: {labels}, values: [[timestamp, line], ...]}]}}
        result_data = json.loads(result)

        data = result_data.get("data", {})
        streams = data.get("result", [])
        total = sum(len(stream.get("values", [])) for stream in streams)

        print(f"✓ Retrieved {total} log entries", file=sys.stderr)

        return {"logs": result_data, "total_entries": total}

    finally:
        if close_client:
            await mcp_client.close()


async def analyze_logs(
    problem_description: str, namespace: str, service: str, limit: int = DEFAULT_LOG_LIMIT
):
    """Complete log analysis workflow: generate LogQL + query logs"""

    print(f"Problem: {problem_description}", file=sys.stderr)

    # Initialize MCP client once for the entire workflow
    print(f"\n{'=' * 60}", file=sys.stderr)
    print(f"Initializing MCP client", file=sys.stderr)
    print(f"{'=' * 60}", file=sys.stderr)

    mcp_client = MCPClient()
    await mcp_client.init()
    print(f"✓ Connected to MCP servers", file=sys.stderr)

    try:
        # Step 1: Generate LogQL query
        print(f"\n{'=' * 60}", file=sys.stderr)
        print(f"Step 1: Generating LogQL query", file=sys.stderr)
        print(f"{'=' * 60}", file=sys.stderr)

        query = await generate_logql_query(
            problem_description, namespace, service, mcp_client=mcp_client
        )

        # Step 2: Query Loki
        print(f"\n{'=' * 60}", file=sys.stderr)
        print(f"Step 2: Querying Loki", file=sys.stderr)
        print(f"{'=' * 60}", file=sys.stderr)

        results = await query_loki(query, limit, mcp_client=mcp_client)

        # Combine results
        output = {
            "query": query,
            "logs": results["logs"],
            "total_entries": results["total_entries"],
        }

        # Step 3: Display summary
        print(f"\n{'=' * 60}", file=sys.stderr)
        print(f"LOG ANALYSIS COMPLETE", file=sys.stderr)
        print(f"{'=' * 60}", file=sys.stderr)
        print(f"\nQuery: {query}", file=sys.stderr)
        print(f"Total entries: {results['total_entries']}", file=sys.stderr)

        # Output to stdout
        print(json.dumps(output, indent=2))

    finally:
        await mcp_client.close()

@app.command(name="generate-logql")
def generate_logql_cmd(
    problem_description: Annotated[
        str,
        typer.Option(
            "--problem-description", "-p", help="Problem description to analyze"
        ),
    ],
    namespace: Annotated[
        str,
        typer.Option(
            "--namespace", "-n", help="Maverick Text2SQL namespace (e.g., 'default:beer-service')"
        ),
    ],
    service: Annotated[
        str,
        typer.Option(
            "--service", "-s", help="Service name to query logs for (e.g., 'beer-service')"
        ),
    ],
):
    """Generate LogQL query using Maverick MCP"""

    async def _generate():
        client = MCPClient()
        await client.init()
        try:
            query = await generate_logql_query(
                problem_description, namespace, service, mcp_client=client
            )
            output = {"query": query}
            print(json.dumps(output, indent=2))
        finally:
            await client.close()

    try:
        asyncio.run(_generate())
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        raise typer.Exit(1)


@app.command(name="query-logs")
def query_logs_cmd(
    query: Annotated[str, typer.Option("--query", "-q", help="LogQL query to execute")],
    limit: Annotated[
        int,
        typer.Option("--limit", "-l", help="Maximum number of log entries to return"),
    ] = DEFAULT_LOG_LIMIT,
):
    """Execute a LogQL query using Loki MCP"""

    async def _query():
        client = MCPClient()
        await client.init()
        try:
            results = await query_loki(query, limit, mcp_client=client)
            print(json.dumps(results, indent=2))
        finally:
            await client.close()

    try:
        asyncio.run(_query())
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        raise typer.Exit(1)

@app.command(name="analyze-logs")
def run_analyze_logs(
    problem_description: Annotated[
        str,
        typer.Option(
            "--problem-description", "-p", help="Problem description to analyze"
        ),
    ],
    namespace: Annotated[
        str,
        typer.Option(
            "--namespace", "-n", help="Maverick Text2SQL namespace (e.g., 'default:beer-service')"
        ),
    ],
    service: Annotated[
        str,
        typer.Option(
            "--service", "-s", help="Service name to query logs for (e.g., 'beer-service')"
        ),
    ],
    limit: Annotated[
        int,
        typer.Option("--limit", "-l", help="Maximum number of log entries to return"),
    ] = DEFAULT_LOG_LIMIT,
):
    """Run complete log analysis workflow (generate LogQL + query logs)"""
    try:
        asyncio.run(analyze_logs(problem_description, namespace, service, limit))
    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
