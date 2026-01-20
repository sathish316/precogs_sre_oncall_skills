## Steps to use Codd Text2SQL Engine as MCP from Cursor for Metrics/Logs analysis

1. Follow the steps in [Codd Query Engine README](https://github.com/sathish316/codd_query_engine) to install and setup Codd MCP server

2. Follow the steps in [Codd AgentSkills examples README](https://github.com/sathish316/codd_skills_examples) to setup MCP server in Cursor

3. Check if Codd tools are discovered in Cursor. If not, check the troubleshooting guide

4.1 Add [Prometheus MCP](https://github.com/pab1it0/prometheus-mcp-server) to Cursor for Metrics

```json
{
  "mcpServers": {
    "prometheus": {
      "command": "npx",
      "args": ["prometheus-mcp@latest", "stdio"],
      "env": {
        "PROMETHEUS_URL": "http://localhost:9090"
      }
    }
  }
}
```

4.2 Add [Loki MCP](https://github.com/grafana/loki-mcp) to Cursor for Logs

Loki requires a build step:

```bash
go build -o loki-mcp-server ./cmd/server
```

```json
{
  "mcpServers": {
    "lokiserver": {
      "command": "path/to/loki-mcp-server",
      "args": [],
      "env": {
        "LOKI_URL": "http://localhost:3100",
        "LOKI_ORG_ID": "your-default-org-id",
        "LOKI_USERNAME": "your-username",
        "LOKI_PASSWORD": "your-password",
        "LOKI_TOKEN": "your-bearer-token"
      },
      "disabled": false,
      "autoApprove": ["loki_query"]
    }
  }
}
```

4.3 Add [Splunk MCP](https://github.com/livehybrid/splunk-mcp) to Cursor for Logs

TODO

5. Codd Text2SQL Semantic layer requires metadata discovery step to translate Text queries to Semantic Intent and to SQL. Ensure Semantic enrichment of metadata is done by following the steps in Codd README for Semantic Enrichment

```bash

cd codd_query_engine

uv run -m codd_jobs.metrics_semantic_indexer_main --namespace "default:beer-service" --promql-url "http://localhost:9090" --redis-host "localhost" --redis-port 6380 --chromadb-host "localhost" --chromadb-port 8000 --batch-size 10 --limit 400 --skip-if-present --exclude-pattern "^(go|prometheus)"
```

6. Using Codd tools and Metrics/Logs MCP tools from Cursor

6.1 Use Codd tools to find relevant metrics for an issue

> Find 5 relevant Prometheus metrics for debugging the issue - Beer Service List API is returning 5xx errors and Database connection errors

6.2 Use Codd tools to generate PromQL query

> Generate PromQL query for finding 1-min rate of the metric beerservice_api_list_requests. Use Text2SQL namespace "default:beer-service"

> Generate PromQL query for debugging using the metric hikaricp_connections_timeout. Use Text2SQL namespace "default:beer-service" 

6.3 Use Codd tools to generate LogQL query

> Generate LogQL query to check for any errors or exceptions in beer-service logs

7. Troubleshooting

See Skills usage guide for troubleshooting steps.