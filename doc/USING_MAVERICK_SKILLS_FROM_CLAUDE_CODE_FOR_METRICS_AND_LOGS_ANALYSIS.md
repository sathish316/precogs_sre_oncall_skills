## Steps to use Maverick Text2SQL Engine from Claude Code for Metrics/Logs analysis

1. Follow the steps in [Maverick Query Engine README](https://github.com/sathish316/maverick_query_engine) to install and setup Maverick MCP server

2. Semantic enrichment: Maverick Text2SQL Semantic layer requires metadata discovery step to translate Text queries to Semantic Intent to SQL. Ensure Semantic enrichment of metadata is done by following the steps in Maverick README for Semantic Enrichment

```bash

cd maverick_query_engine

uv run -m maverick_jobs.metrics_semantic_indexer_main --namespace "default:beer-service" --promql-url "http://localhost:9090" --redis-host "localhost" --redis-port 6380 --chromadb-host "localhost" --chromadb-port 8000 --batch-size 10 --limit 400 --skip-if-present --exclude-pattern "^(go|prometheus)"
```

3. Install Metrics Analyzer skill in Claude code to Analyze Metrics

3.1 Install skill

```bash
mkdir -p .claude/skills
cp -r /path/to/maverick_agentskills_examples/maverick_skills/metric_analyzer .claude/skills
```

or

ClaudeCode(CC)> install project skills from the directory /path/to/maverick_agentskills_examples/maverick_skills/metric_analyzer

or 

For skill development, consider Symlinks as indicated in Troubleshooting section

3.2 Restart Claude code and check if the skill is installed

```bash
CC> /skills
or
CC> what skills do you have?
```

3.3 Invoke the skill

> Use Metrics analyzer skill to find 5 relevant Prometheus metrics for the issue - "Beer Service List API is returning 5xx errors and Database connection errors"

> Use Metrics analyzer skill to Generate PromQL and Execute query for finding 1-min rate of the metric beerservice_api_list_requests. Use Text2SQL namespace "default:beer-service"

> Use Metrics analyzer skill to Generate PromQL and Execute query for debugging using the metric hikaricp_connections_timeout. Use Text2SQL namespace "default:beer-service" 

> Use Metrics analyzer skill to analyze the issue - "Beer Service List API is returning 5xx errors"

3.4 Troubleshooting

This skill connects to Prometheus using MCP server. Change mcp.json configuration if required to adjust Prometheus settings.

4. Install Log Analyzer skill in Claude code to Analyze Logs

4.1 Start Loki MCP Server

This skill connects to Loki using MCP server. Change mcp.json configuration if required to adjust Loki settings. Steps to start [Loki MCP server](https://github.com/grafana/loki-mcp) as http server:

```bash
# build loki mcp server
go build -o loki-mcp-server ./cmd/server

# start loki mcp server
nohup ./loki-mcp-server > loki-mcp-server.log 2>&1 &

# stop loki mcp server
ps aux | grep loki-mcp-server
kill -9 <pid>
```

4.2 Install skill

```bash
mkdir -p .claude/skills
cp -r /path/to/maverick_agentskills_examples/maverick_skills/log_analyzer .claude/skills
```

or

ClaudeCode(CC)> install project skills from the directory /path/to/maverick_agentskills_examples/maverick_skills/log_analyzer

or

For skill development, consider Symlinks as indicated in Troubleshooting section

4.3 Restart Claude code and check if the skill is installed

> /skills

or

CC> what skills do you have?

4.4 Invoke the skill and check if it works

> Use Log analyzer skill to Generate LogQL query for the issue - "Beer Service Get API is failing"

> Use Log analyzer skill to analyze the issue - "Beer Service Get API is failing"

# Troubleshooting

1. Symlinks
Symlink the skill instead of installing it to make sure claude code can edit the skill in one place

```bash
mkdir -p .claude/skills
ln -s /path/to/maverick_skills_examples/maverick_skills/metric_analyzer .claude/skills/metric_analyzer
ln -s /path/to/maverick_skills_examples/maverick_skills/log_analyzer .claude/skills/log_analyzer
```

2. Loki MCP server not available

Clone or update the Loki MCP server submodule.
Build and start Loki MCP HTTP server.

```bash
# clone from submodule
git submodule init && git submodule update
cd /path/to/maverick_agentskills_examples/mcp/loki-mcp

# clone in a fresh dir
git clone https://github.com/grafana/loki-mcp.git
cd loki-mcp

# build Loki MCP server
go build -o loki-mcp-server ./cmd/server

# start Loki MCP HTTP server
nohup ./loki-mcp-server > loki-mcp-server.log 2>&1 &
```

3. Query execution returns 0 results

3.1 Go to Loki console in Grafana and debug with generated query to find the issue.

3.2 Use the following skill to debug the query

> Use Log analyzer skill to query logs for the query - "{service_name=\"beer-service\"} |~ \"(?i)error|exception\""

# Appendix

5. Splunk Log analyzer skill - TODO

6. E2E Oncall Companion skill - TODO