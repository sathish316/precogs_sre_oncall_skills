# Maverick AgentSkills Examples

## Overview

This is a companion repo for [Maverick Text2SQL Engine](https://github.com/sathish316/maverick_query_engine) with usage examples for [MCP server](https://modelcontextprotocol.io/docs/getting-started/intro) or [AgentSkills](https://agentskills.io/home)

## What is AgentSkills

AgentSkills is a portable standard for AI Agent skills released by Anthropic for packaging Skills as a combination of Prompt, Resources, Scripts - https://agentskills.io/home. It is supported by Claude Code, Codex CLI, Cursor etc.

For more details on AgentSkills, refer to Anthropic's blog announcement - https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills

## Architecture

<img src="maverick_agentskills_architecture.drawio.png" alt="Maverick AgentSkills Architecture">

## AgentSkills Usage Examples

### Using Maverick AgentSkills from ClaudeCode

Follow the steps in [Using Maverick Skills from Claude Code for Metrics/Logs analysis](doc/USING_MAVERICK_SKILLS_FROM_CLAUDE_CODE_FOR_METRICS_AND_LOGS_ANALYSIS.md) to use Maverick Text2SQL Engine as a Skill from Claude Code

Demo video for LogAnalyzer skill - https://youtu.be/T9wKbCRUHMI

<p align="center">
  <a href="https://youtu.be/T9wKbCRUHMI">
    <img src="https://img.youtube.com/vi/T9wKbCRUHMI/0.jpg" />
  </a>
</p>

Demo video for MetricAnalyzer skill - TODO

### Using Maverick AgentSkills from Codex

The steps for Codex are similar to Claude Code, except they are stored in `.codex/skills` directory. Refer to https://developers.openai.com/codex/skills/ for more details for Codex Skills.

## MCP Usage Examples

Follow the steps in Maverick Query Engine README to install and setup the MCP server.

### Using Maverick MCP from Cursor

Add the following to mcp.json of Cursor

```json
{
    "mcpServers": {
        "maverick": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/path/to/maverick_query_engine",
                "python",
                "-m",
                "maverick_mcp_server.server"
            ],
            "env": {
                "PYTHONPATH": "/path/to/maverick_query_engine"
            }
        }
    }
}
```

### Using Maverick MCP from Claude Code

Add the following to .mcp.json of Claude Code

```json
{
    "mcpServers": {
        "maverick": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/path/to/maverick_query_engine",
                "python",
                "-m",
                "maverick_mcp_server.server"
            ],
            "env": {
                "PYTHONPATH": "/path/to/maverick_query_engine"
            }
        }
    }
}
```

### Queries using Maverick Text2SQL MCP

1. Find metric names related to the following issue - BeerService Get API is unresponsive with Redis connection errors
2. Generate a PromQL query to get HTTP 5xx one min rate for BeerService List API
3. Generate a LogQL query to check for database connection errors
4. Generate a Splunk query to check for database connection errors
5. Generate a MySQL query to find Top 10 most sold items from last week's orders
6. Generate a Neo4j Cypher query to find co-actors of Tom Hanks's co-actors in movies database

## Eval suite

Maverick AgentSkills examples contains comprehensive Evals for comparing the effectiveness of Maverick Text2SQL Engine for different real-world usecases. More details on the Eval suite will be added soon.

## Links
* Discord channel - #TOLINK
* Using Maverick from Code-first Agent frameworks - #TOLINK