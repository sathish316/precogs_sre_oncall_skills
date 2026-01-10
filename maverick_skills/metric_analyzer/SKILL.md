---
name: MetricAnalyzer
description: Analyze metrics to debug alerts or incidents
---

# Metrics Analyzer skill

This skill allows the user to analyze metrics from Prometheus and other metrics systems

Steps to execute the metric analysis workflow:

1. Ask user for the Maverick Text2SQL namespace if not provided (required for PromQL query construction)

2. Ask the user for a problem description to analyze if not provided

3. Based on the problem context, generate a semantic query in less than 200 characters to identify relevant metrics

Execute the full analysis with:
```bash
cd ./script
uv run orchestrate.py full-analysis \
    --problem-description "$PROBLEM_DESCRIPTION" \
    --namespace "$MAVERICK_TEXT2SQL_NAMESPACE" \
    --semantic-query "$SEMANTIC_QUERY" \
    --time-range "1h" \
    --max-metrics 5
```

The `full-analysis` command will:
1. Search for relevant metrics using Maverick Text2SQL MCP
2. For each relevant metric:
   - Generate PromQL query using Maverick Text2SQL MCP
   - Execute PromQL query using Prometheus MCP
   - Store results in CSV format: timestamp,value
3. Analyze each metric CSV for anomalies using IQR algorithm
4. Save combined analysis results to `/tmp/metrics_analysis_<timestamp>/metrics_analysis.json`

Output format:
```json
{
  "metrics_analysis": {
    "metric_name": {
      "analysis": "Found 5 anomalies out of 240 data points (2.08%)",
      "statistics": {
        "total_points": 240,
        "anomaly_count": 5,
        "anomaly_percentage": 2.08,
        "mean": 127.45,
        "std": 12.34,
        "min": 100.0,
        "max": 180.0,
        "q1": 120.0,
        "q3": 135.0,
        "iqr": 15.0,
        "lower_bound": 97.5,
        "upper_bound": 157.5
      },
      "anomalies": [
        {
          "timestamp": "2026-01-10T10:05:00Z",
          "value": 180.0,
          "deviation": "above"
        }
      ]
    }
  }
}
```

## Available Commands

The MetricAnalyzer skill provides commands via `orchestrate.py` for different use cases:

### Command: `search-metrics`

Search for relevant metrics using semantic search:

```bash
cd ./script
uv run orchestrate.py search-metrics \
    --query "API errors and database issues" \
    --namespace "default:beer-service" \
    --limit 10
```

**Output**: JSON array of metric names
```json
[
  "beerservice_api_list_requests",
  "hikaricp_connections_timeout",
  "http_server_requests_seconds"
]
```

### Command: `generate-promql`

Generate PromQL queries for known metrics:

```bash
cd ./script
uv run orchestrate.py generate-promql \
    --metrics '["http_requests_total","db_connections"]' \
    --namespace "default:beer-service"
```

Or with comma-separated metrics:
```bash
uv run orchestrate.py generate-promql \
    --metrics "http_requests_total,db_connections" \
    --namespace "default:beer-service"
```

**Output**: JSON object mapping metrics to PromQL queries
```json
{
  "http_requests_total": "rate(http_requests_total[5m])",
  "db_connections": "hikaricp_connections_active"
}
```

### Command: `query-metrics`

Query metrics from Prometheus and save to CSV files:

```bash
cd ./script
uv run orchestrate.py query-metrics \
    --metrics '["http_requests_total"]' \
    --namespace "default:beer-service" \
    --time-range "1h" \
    --output-dir /tmp/metrics
```

**Output**: JSON with list of generated CSV files

### Command: `analyze-anomalies`

Analyze CSV files for anomalies using IQR algorithm:

```bash
cd ./script
uv run orchestrate.py analyze-anomalies \
    --input /tmp/metrics \
    --output /tmp/analysis.json
```

Or analyze a single CSV file:
```bash
uv run orchestrate.py analyze-anomalies \
    --input /path/to/metric.csv \
    --output /path/to/output.json
```

**Output**: JSON with anomaly analysis results

### Command: `full-analysis`

Run complete end-to-end metrics analysis (search + generate PromQL + query + analyze):

```bash
cd ./script
uv run orchestrate.py full-analysis \
    --problem-description "Beer Service List API returning 5xx errors" \
    --namespace "default:beer-service" \
    --time-range "1h" \
    --max-metrics 5
```

**Output**: Full metrics analysis JSON (see format above)
