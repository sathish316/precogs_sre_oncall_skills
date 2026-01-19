---
name: MetricAnalyzer
description: Analyze metrics to debug alerts or incidents
---

# Metrics Analyzer skill

This skill allows the user to analyze metrics from Prometheus and other metrics systems

Steps to execute the metric analysis workflow:

1. Ask user for the Maverick Text2SQL namespace if not provided (required for PromQL query construction)

2. Ask the user for a problem description to analyze if not provided

3. Based on the problem context, generate a semantic query in less than 200 characters to identify relevant metrics. Use the command `search-metrics` to search for relevant metrics for the semantic query. Ask the user how many relevant metrics they want to analyze, default to 5.

4. Ask the user for the list of metric names that they want to analyze. The user should be able to provide this list in any form - one metric at a time, comma separated list of metric names, a multi-select checkbox to select potential metric names to analyze.

5. For each metric selected by the user, check if the metric name ends with Spring Micrometer suffixes like `_requests`, `_seconds`. If it does, ask the user if this metric needs Spring Micrometer transformation?. Based on the user's response, set the `--spring-micrometer-transform` flag accordingly when running the `metric-analysis` command.

6. For each metric selected by the user, perform the metric-analysis workflow for each metric and summarize the analysis results.

## Metric Analysis Workflow

The Metric Analysis workflow for each metric should:
1. Generate PromQL query using the command `generate-query`, which internally uses Maverick Text2SQL MCP
2. Execute PromQL query using the command `query-metrics`, which internally uses Prometheus MCP and Store results in CSV format with filename in the format "$HOME/tmp/${problem_alias}_${metric_name}.csv" and contents in the format: timestamp,value
4. Analyze each metric CSV for anomalies using the command `analyze-anomalies`
5. Save analysis results to a file in the format "$HOME/tmp/${problem_alias}_${metric_name}_analysis.csv"
6. Reason about the problem using the analysis results of each metric and summarize the results.

Guidelines:
1. Use the `meter_type` obtained from search-metrics results.
2. The `--problem-alias` is a short hyphenated identifier derived from the problem description, used for naming output files (e.g., "API errors and database issues" → "api-db-errors").

## Available Commands

The MetricAnalyzer skill provides commands via `orchestrate.py` for different use cases:

### Command: `search-metrics`

Search for relevant metrics using semantic search:

```bash
cd ./script
uv run orchestrate.py search-metrics \
    --problem-description "API errors and database issues" \
    --namespace "default:beer-service" \
    --limit 5
```

**Output**: JSON array of metric objects with metadata including `meter_type`. Use the `meter_type` in subsequent calls to `generate-query` and `metric-analysis` commands.
```json
[
  {
    "metric_name": "beerservice_api_list_requests",
    "meter_type": "counter",
    "description": "Request count to BeerService API list endpoint"
  },
  {
    "metric_name": "hikaricp_connections_timeout",
    "meter_type": "counter",
    "description": "Connection acquisition failures due to timeout"
  },
  {
    "metric_name": "http_server_requests_seconds",
    "meter_type": "histogram",
    "description": "HTTP server request latency"
  }
]
```

### Command: `generate-query`

Generate PromQL queries for a given metric name and problem description and intent description. Come up with an intent description that is suitable for the problem description and metric name and/or metadata. Pass the `meter_type` from search-metrics results to help generate accurate queries:

```bash
cd ./script
uv run orchestrate.py generate-query \
    --problem-description "API errors and database issues" \
    --intent-description "Query the 1-min rate of the metric beerservice_api_list_requests" \
    --metric-name "beerservice_api_list_requests" \
    --namespace "default:beer-service" \
    --service "beer-service" \
    --meter-type "counter" \
    --spring-micrometer-transform  # Optional: Include flag for Spring Micrometer related transformation of metric name
```


### Command: `query-metrics`

Execute PromQL query for a given metric expression and save to CSV file. Come up with a problem alias that is suitable for the problem description:

```bash
cd ./script
uv run orchestrate.py query-metrics \
    --problem-alias "api-errors-and-database-issues" \
    --metric-name "beerservice_api_list_requests" \
    --metric-expression "beerservice_api_list_requests" \
    --namespace "default:beer-service" \
    --time-range "1h" \
```

**Output**: JSON with CSV file path

### Command: `analyze-anomalies`

Analyze CSV files for anomalies using IQR algorithm:

```bash
cd ./script
uv run orchestrate.py analyze-anomalies \
    --input "$HOME/tmp/${problem_alias}_${metric_name}.csv" \
    --output "$HOME/tmp/${problem_alias}_${metric_name}_analysis.json"
```
**Output**: JSON with anomaly analysis results
