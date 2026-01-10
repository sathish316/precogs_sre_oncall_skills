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

6. Using Maverick tools and Metrics/Logs MCP tools from Cursor

6.1 Use Maverick tools to find relevant metrics for an issue

TODO

6.2 Use Maverick tools to generate PromQL query

TODO

6.3 Use Maverick tools to generate LogQL query

TODO

6.4 Use Maverick tools for E2E Troubleshooting using Metrics and Logs

TODO