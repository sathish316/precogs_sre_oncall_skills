## Steps to use Maverick Text2SQL Engine from Cursor for Metrics/Logs analysis

1. Follow the steps in [Maverick Query Engine README](https://github.com/sathish316/maverick_query_engine) to install and setup Maverick MCP server

2. Follow the steps in [Maverick AgentSkills examples README](https://github.com/sathish316/maverick_agentskills_examples) to setup MCP server in Cursor

3. Check if Maverick tools are discovered in Cursor. If not, check the troubleshooting guide

4. Add [Prometheus MCP](https://github.com/pab1it0/prometheus-mcp-server) to Cursor for Metrics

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

5.1 Add [Loki MCP](https://github.com/grafana/loki-mcp) to Cursor for Logs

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

5.2 Add [Splunk MCP](https://github.com/livehybrid/splunk-mcp) to Cursor for Logs

TODO

6. Maverick Text2SQL Semantic layer requires metadata discovery step to translate Text queries to Semantic Intent and to SQL. Ensure Semantic enrichment of metadata is done by following the steps in Maverick README for Semantic Enrichment

```bash

cd maverick_query_engine

uv run -m maverick_jobs.metrics_semantic_indexer_main --namespace "default:beer-service" --promql-url "http://localhost:9090" --redis-host "localhost" --redis-port 6380 --chromadb-host "localhost" --chromadb-port 8000 --batch-size 10 --limit 400 --skip-if-present --exclude-pattern "^(go|prometheus)"
```

7. Using Maverick tools and Metrics/Logs MCP tools from Cursor

7.1 Use Maverick tools to find relevant metrics for an issue

> Find 5 relevant Prometheus metrics for debugging the issue - Beer Service List API is returning 5xx errors and Database connection errors

7.2 Use Maverick tools to generate PromQL query

> Generate PromQL query for finding 1-min rate of the metric beerservice_api_list_requests. Use Text2SQL namespace "default:beer-service"
> Generate PromQL query for debugging using the metric hikaricp_connections_timeout. Use Text2SQL namespace "default:beer-service" 

7.3 Use Maverick tools to generate LogQL query

> Generate LogQL query to check for any errors or exceptions in beer-service logs

7.4 Use Maverick tools for E2E Troubleshooting using Metrics and Logs

**Example: Complete E2E Troubleshooting Prompt for Beer Service**

```markdown
### Problem Definition
I'm debugging an issue with Beer Service:
- Service: beer-service
- Symptoms: "List API returning 5xx errors, suspected database connection issues"
- Text2SQL namespace: "default:beer-service"

### Step 1: Find Relevant Metrics
Find 3 relevant Prometheus metrics for debugging the issue: 
"Beer Service List API is returning 5xx errors and experiencing database connection problems"

### Step 2: Generate PromQL Queries
Generate PromQL queries for debugging using the 3 relevant metrics. Use Text2SQL namespace "default:beer-service":

Let's say the generated queries are QUERY1, QUERY2, QUERY3.

### Step 3: Execute Metrics Queries
Execute the generated PromQL queries QUERY1, QUERY2, QUERY3 using the `prometheus_query_range` tool for last 1 hour and analyze the results. Use RFC3339 format for the start and end time.

### Step 4: Generate LogQL Query
Generate LogQL query to check for errors or exceptions in beer-service logs.

### Step 5: Execute Log Query
Execute the LogQL query using the `loki_query` tool for last 1 hour. Use RFC3339 format for the start and end time.

### Step 6: Root Cause Analysis
Based on metrics analysis and logs analysis:
- Identify the root cause of the issue
- Suggest remediation steps
```
