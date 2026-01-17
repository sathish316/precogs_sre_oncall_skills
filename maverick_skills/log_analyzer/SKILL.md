---
name: LogAnalyzer
description: Analyze logs to investigate errors and exceptions
---

# Log Analyzer skill

This skill allows the user to analyze logs from Loki and other log aggregation systems

Steps to execute the log analysis workflow:

1. Ask the user for a problem description to analyze if not provided

2. Ask user for the Maverick Text2SQL namespace if not provided (required for LogQL query construction)

3. Ask the user for the service name if not provided (e.g., 'beer-service')

4. Generate and execute LogQL query to investigate the issue:

```bash
cd ./script
uv run orchestrate.py analyze-logs \
    --problem-description "Beer Service List API is returning 5xx errors" \
    --namespace "default:beer-service" \
    --service "beer-service" \
    --time-range "1h" \
    --limit 100
```

The `analyze-logs` command will:
1. Generate LogQL query using Maverick Text2SQL MCP to find errors/exceptions
2. Execute LogQL query using Loki MCP
3. Return the log entries that match the query

Output format:
```json
{
  "query": "{namespace=\"beer-service\"} |= \"error\" or \"exception\"",
  "logs": [
    {
      "timestamp": "2026-01-13T10:05:00Z",
      "labels": {
        "namespace": "beer-service",
        "pod": "beer-service-5f4b6c7d8e-9xyz",
        "level": "ERROR"
      },
      "line": "java.lang.NullPointerException at com.example.BeerService.list(BeerService.java:45)"
    }
  ],
  "total_entries": 15
}
```

## Available Commands

The LogAnalyzer skill provides commands via `orchestrate.py` for different use cases:

### Command: `generate-logql`

Generate LogQL query for finding errors and exceptions:

```bash
cd ./script
uv run orchestrate.py generate-logql \
    --problem-description "Beer Service List API returning 5xx errors" \
    --namespace "default:beer-service" \
    --service "beer-service"
```

**Output**: JSON with generated LogQL query
```json
{
  "query": "{namespace=\"beer-service\"} |= \"5xx\" or \"error\" or \"exception\""
}
```

### Command: `query-logs`

Execute a LogQL query using Loki MCP:

```bash
cd ./script
uv run orchestrate.py query-logs \
    --query '{namespace="beer-service"} |= "error"' \
    --time-range "1h" \
    --limit 100
```

**Output**: JSON with log entries
```json
{
  "logs": [
    {
      "timestamp": "2026-01-13T10:05:00Z",
      "labels": {...},
      "line": "Error message here"
    }
  ],
  "total_entries": 15
}
```

### Command: `analyze-logs`

Complete end-to-end log analysis (generate LogQL + query logs):

```bash
cd ./script
uv run orchestrate.py analyze-logs \
    --problem-description "Beer Service List API is returning 5xx errors" \
    --namespace "default:beer-service" \
    --service "beer-service" \
    --time-range "1h" \
    --limit 100
```

**Output**: Full log analysis JSON (see format above)
