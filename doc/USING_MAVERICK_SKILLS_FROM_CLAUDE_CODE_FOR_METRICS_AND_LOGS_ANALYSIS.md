## Steps to use Maverick Text2SQL Engine from Claude Code for Metrics/Logs analysis

1. Follow the steps in [Maverick Query Engine README](https://github.com/sathish316/maverick_query_engine) to install and setup Maverick MCP server

2. Install Metrics Analyzer skill in Claude code

2.1 Install skill

2.2 Restart Claude code and check if the skill is installed

2.3 Invoke the skill and check if it works

> Use Metrics analyzer skill to find 5 relevant Prometheus metrics for debugging the issue - Beer Service List API is returning 5xx errors and Database connection errors

> Use Metrics analyzer skill to Generate PromQL query for finding 1-min rate of the metric beerservice_api_list_requests. Use Text2SQL namespace "default:beer-service"

> Use Metrics analyzer skill to Generate PromQL query for debugging using the metric hikaricp_connections_timeout. Use Text2SQL namespace "default:beer-service" 

> Use Metrics analyzer skill to Execute generated PromQL query from previous step

> Use Metrics analyzer skill to Execute generated PromQL query from previous step and check if there are any anomalies

2.4 Troubleshooting

This skill connects to Prometheus using MCP server. Change mcp.json configuration if required to adjust Prometheus settings.

3. Install Log Analyzer skill in Claude code

3.1 Install skill

3.2 Restart Claude code and check if the skill is installed

3.3 Invoke the skill and check if it works

> Use Log analyzer skill to Generate LogQL query to check for any errors or exceptions in beer-service logs

3.4 Troubleshooting

This skill connects to Loki using MCP server. Change mcp.json configuration if required to adjust Loki settings. [Loki MCP server](https://github.com/grafana/loki-mcp) requires a build step:

```bash
go build -o loki-mcp-server ./cmd/server
```

Splunk Log analyzer steps - TODO

4. Install Oncall Companion skill in Claude code

4.1 Install skill

4.2 Restart Claude code and check if the skill is installed

4.3 Invoke the skill and check if it works

> Use Oncall Companion skill to analyze metrics and logs and troubleshoot the issue - "Beer Service List API is returning 5xx errors and Database connection errors"

4.4 Troubleshooting

4.4.1 Semantic enrichment: Maverick Text2SQL Semantic layer requires metadata discovery step to translate Text queries to Semantic Intent to SQL. Ensure Semantic enrichment of metadata is done by following the steps in Maverick README for Semantic Enrichment

```bash

cd maverick_query_engine

uv run -m maverick_jobs.metrics_semantic_indexer_main --namespace "default:beer-service" --promql-url "http://localhost:9090" --redis-host "localhost" --redis-port 6380 --chromadb-host "localhost" --chromadb-port 8000 --batch-size 10 --limit 400 --skip-if-present --exclude-pattern "^(go|prometheus)"
```