# Codd AgentSkills Examples

## Overview

This is a companion repo for [Codd Text2SQL Engine](https://github.com/sathish316/codd_query_engine) with usage examples as [MCP server](https://modelcontextprotocol.io/docs/getting-started/intro) or [AgentSkills](https://agentskills.io/home)

Codd is a Text2SQL Engine that can be used by AI Coding Agents (Claude Code, Codex, Cursor) to query Databases (MySQL, Postgres, Neo4j etc) and Observability systems (Prometheus, Loki, Splunk etc)

## What is AgentSkills

AgentSkills is a [portable standard for AI Agent skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) released by Anthropic for packaging Skills as a combination of Prompt, Resources, Scripts - https://agentskills.io/home. It is supported by Claude Code, Codex CLI, Cursor etc.

## Architecture

<img src="codd_agentskills_architecture.drawio.png" alt="Codd AgentSkills Architecture">

## AgentSkills Usage Examples

### Using Codd AgentSkills from ClaudeCode

Follow the steps in [Using Codd Skills from Claude Code for Metrics/Logs analysis](doc/USING_CODD_SKILLS_FROM_CLAUDE_CODE_FOR_METRICS_AND_LOGS_ANALYSIS.md) to use Codd Text2SQL Engine as a Skill from Claude Code

LogAnalyzer skill demo - https://youtu.be/T9wKbCRUHMI

<p align="center">
  <a href="https://youtu.be/T9wKbCRUHMI">
    <img src="https://img.youtube.com/vi/T9wKbCRUHMI/0.jpg" />
  </a>
</p>

MetricAnalyzer skill demo - https://youtu.be/U9SqFeNSITk

<p align="center">
  <a href="https://youtu.be/U9SqFeNSITk">
    <img src="https://img.youtube.com/vi/U9SqFeNSITk/0.jpg" />
  </a>
</p>

### Using Codd AgentSkills from Codex

The steps for Codex are similar to Claude Code, except they are stored in `.codex/skills` directory. Refer to https://developers.openai.com/codex/skills/ for more details for Codex Skills.

## MCP Usage Examples

Follow the steps in Codd Query Engine README to install and setup the MCP server.

Follow the steps in [Using Codd MCP for Metrics/Logs analysis](doc/USING_CODD_MCP_FROM_CURSOR_FOR_METRICS_AND_LOGS_ANALYSIS.md) to use Codd Text2SQL Engine as a MCP server from supported tools.

### Using Codd MCP from Cursor

Add the following to mcp.json of Cursor

```json
{
    "mcpServers": {
        "codd": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/path/to/codd_query_engine",
                "python",
                "-m",
                "codd_mcp_server.server"
            ],
            "env": {
                "PYTHONPATH": "/path/to/codd_query_engine"
            }
        }
    }
}
```

### Using Codd MCP from Claude Code

Add the following to .mcp.json of Claude Code

```json
{
    "mcpServers": {
        "codd": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/path/to/codd_query_engine",
                "python",
                "-m",
                "codd_mcp_server.server"
            ],
            "env": {
                "PYTHONPATH": "/path/to/codd_query_engine"
            }
        }
    }
}
```

### Queries using Codd Text2SQL MCP

1. Find metric names related to the following issue - ProfileService Get API is unresponsive with database connection errors
2. Generate PromQL query to get HTTP 5xx one min rate for ProfileService GetProfilePhotos List API
3. Generate LogQL query to check for database connection errors
4. Generate Splunk query to check for authentication errors
5. Generate MySQL query to find Top 10 most sold items from last week's orders
6. Generate Neo4j Cypher query to find co-actors of Tom Hanks's co-actors in movies database

## Evals

[TODO] Codd AgentSkills examples contains Evals for comparing the effectiveness of Codd Text2SQL Engine for different real-world query analysis usecases. Eval suite for simulated faults is currently powered by this test service - https://github.com/sathish316/beer-service-sandbox

## Links
Discord - https://discord.gg/waPeb9AvR

## LICENSE

MIT License - see the [LICENSE](LICENSE) file for details