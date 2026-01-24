# PreCogs SRE and Oncall Skills

## Overview

This is a collection of SRE and Oncall skills that can be installed and used from Claude Code, Codex, Cursor and any system that supports AgentSkills (https://agentskills.io/home).

It was originally a companion repo for [Codd Text2SQL Engine](https://github.com/sathish316/codd_query_engine), which optimized the access pattern of Metrics and Logs systems by adding a Semantic layer and Text2SQL layer, to make querying relevant telemetry data and generate accurate queries easier for AI agents. The original skills supported were: `metrics_analyzer` and `log_analyzer`.

PreCogs is an extension with more SRE and Oncall skills for:
1. Alert enrichment and understanding
2. Incident enrichment and understanding
3. E2E Oncall companion workflow
4. E2E SRE companion workflow
5. Metrics analysis (Prometheus and more to come)
6. Log analysis (Loki, Splunk and more to come)
7. Metrics anomaly detection

It is a Skills based framework for adding more intelligence layers in the future (Correlation, Causation etc) and customizing them as per your own environment needs.

The name [PreCogs](https://minorityreport.fandom.com/wiki/Precogs) is inspired by the PreCrime team in the movie [Minority Report](https://en.wikipedia.org/wiki/Minority_Report_(film))

## What is AgentSkills

AgentSkills is a [portable standard for AI Agent skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) released by Anthropic for packaging Skills as a combination of Prompt, Resources, Scripts - https://agentskills.io/home. It is supported by Claude Code, Codex CLI, Cursor etc.

## Architecture

<img src="codd_agentskills_architecture.drawio.png" alt="Codd AgentSkills Architecture">

## PreCogs Skills Usage Examples

### Using PreCogs Skills from ClaudeCode

Follow the steps in [Using Skills from Claude Code for Metrics/Logs analysis](doc/USING_SKILLS_FROM_CLAUDE_CODE_FOR_METRICS_AND_LOGS_ANALYSIS.md) to use SRE/Oncall skills, Metrics analyzer, Log analyzer, Codd Text2SQL Engine as Skills from Claude Code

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

### Using PreCogs Skills from Codex

The steps for using PreCogs skills from Codex are similar to Claude Code, except they are stored in `.codex/skills` directory. Refer to https://developers.openai.com/codex/skills/ for more details for Codex Skills.

### Using PreCogs Skills from Cursor

The steps for using PreCogs skills from Cursor are similar to Claude Code, except they are stored in `.cursor/skills` directory. Refer to https://cursor.com/docs/context/skills for more details for Cursor Skills.

## PreCogs Prompt Examples

### E2E Analysis prompts

1. Use PreCogs SRE companion skill to investigate the incident - "Beer Service Get API is failing"
2. Use PreCogs Oncall companion skill to investigate the incident - "Beer Service List API is failing"

### Metrics Analysis prompts

1. Use Metrics analyzer skill to Analyze the issue - "Beer Service List API is failing with database connection errors"
2. Use Metrics analyzer skill to search for 5 relevant Prometheus metrics for the issue - "Beer Service List API is failing with database connection errors"
3. Use Metrics analyzer skill to Generate PromQL to fetch one min rate for the metric "beerservice_api_list_requests" or "hikaricp_connections_timeout"
4. Use Metrics analyzer skill to Query Prometheus using the generated query for metric "beerservice_api_list_requests" or "hikaricp_connections_timeout"
5. Use Metrics analyzer skill to analyze anomalies for the metrics queried for the metric "beerservice_api_list_requests" or "hikaricp_connections_timeout"

### Logs Analysis prompts

1. Use Log analyzer skill to Generate LogQL query for the issue - "Beer Service Get API is failing"
2. Use Log analyzer skill to analyze the issue - "Beer Service Get API is failing"

### Other useful prompts

1. Find metric names related to the following issue - ProfileService Get API is unresponsive with database connection errors
2. Generate PromQL query to get HTTP 5xx one min rate for ProfileService GetProfilePhotos List API
3. Generate LogQL query to check for database connection errors
4. Generate Splunk query to check for authentication errors

## Evals

[TODO] PreCogs Skills will soon contain Evals based on OpenTelemetry sandbox and simulated faults for comparing the effectiveness of PreCogs Skills for different real-world SRE/Oncall analysis usecases

## Links
Discord - https://discord.gg/waPeb9AvR

## LICENSE

MIT License - see the [LICENSE](LICENSE) file for details
