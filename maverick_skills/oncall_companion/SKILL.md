---
name: SRE Problem Investigator
description: Analyze oncall and SRE problems like Alerts and Incidents to perform Root-Cause Analysis using Metrics, Logs, Traces etc.
---

# SRE Problem Investigator

A comprehensive skill for conducting systematic root-cause analysis of alerts and incidents using metrics, logs, and structured reasoning.

## Overview

This skill guides you through a methodical investigation process to identify the root cause of production problems. It supports both alerts and incidents from common management platforms, enriches problem data, analyzes observability signals, and produces a structured root-cause analysis report.

## Workflow Summary

```
┌─────────────────┐         ┌─────────────────┐
│  1. Problem     │────────▶│  2. Enrich      │
│     Input       │         │     Problem     │
└─────────────────┘         └─────────────────┘
                                      │
        ┌─────────────────────────────┘
        ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  3. Create      │────▶│  4. AI-Powered  │────▶│  5. Analyze     │
│    Investigation│     │     Enrichment  │     │     Metrics     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                                        │
        ┌───────────────────────────────────────────────┘
        ▼
┌─────────────────┐     ┌─────────────────┐
│  6. Analyze     │────▶│  7. Root Cause  │
│     Logs        │     │     Analysis    │
└─────────────────┘     └─────────────────┘
```

---

## Step 1: Get Problem Description

### Instructions

Ask the user to provide a description of the problem they are investigating.

**Prompt the user:**

> Please describe the problem you're investigating. This can be:
> - An **alert** that was triggered (e.g., "High CPU usage alert on payment-service")
> - An **incident** that was reported (e.g., "Users unable to complete checkout")

---

## Step 2: Create Investigation ID and Enrich Problem with AI Intelligence

Generate a unique investigation ID and store problem.json in investigation directory

### Bash Commands

```bash
# Generate investigation id
INVESTIGATION_UUID=$(uuidgen)
echo "Generated Investigation ID: $INVESTIGATION_UUID"

# Track investigation in a temp directory
export CURRENT_INVESTIGATION_ID=$INVESTIGATION_UUID
mkdir -p /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID

# Confirm directory creation
echo "Investigation directory created: /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID"
ls -la /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID

# Create problem.json file
cat > /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/problem.json << 'EOF'
{
  "problem_id": "$CURRENT_INVESTIGATION_ID",
  "problem_type": "<alert|incident>",
  "description": "<description>",
  "created_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  ...
}
EOF
```

Enrich Problem with AI Intelligence. Ask clarifying questions to user if data is missing. Update `problem.json` with enriched fields:

### Enriched Fields Schema

```json
{
  "problem_id": "$CURRENT_INVESTIGATION_ID",
  "problem_type": "alert|incident",
  "description": "...",
  "enriched_fields": {
    "problem_alias": "Short memorable name for the problem (e.g., 'checkout-timeout-issue')",
    "problem_summary": "Concise 1-2 sentence summary of the problem",
    "impacted_services": ["service1", "service2"],
    "impacted_components": ["component1", "component2"],
    "system_impact_types": ["system_impact", "feature_impact", "database", "performance", "availability", "others"],
    "resource_impact_types": ["cpu_impact", "memory_impact", "disk_impact", "network_impact", "others"],
    "symptom_types": ["throughput_degradation", "latency_degradation", "saturation_degradation", "error_increase"],
  }
}
```

## Step 3: Analyze Metrics

Invoke the `metrics_analyzer` skill to identify and analyze relevant metrics for anomalies, outliers, trend changes, threshold violations, etc.

### Metrics Analyzer Invocation

The metrics_analyzer skill knows which metrics system is in use. Supported systems:
- **Prometheus**

### Instructions for metrics_analyzer

```
Invoke the metrics_analyzer skill with the following context:

1. Read the problem context from: /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/problem.json

2. Based on the impacted services and symptoms, identify relevant metrics using the CodeBlock :
   - Service-level metrics (latency, throughput, error rate)
   - Resource metrics (CPU, memory, disk, network)
   - Dependency metrics (database connections, cache hit rate)
   - Custom application metrics

3. Query the metrics system for:
   - Time range: Based on problem timeline
   - Services: From impacted_services list
   - Metric types: Based on symptom_types and resource_impact_types

4. Analyze metrics for:
   - Anomalies and outliers
   - Trend changes
   - Threshold violations
   - Correlations with problem timeline

5. Output analysis to: /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/metrics_analysis.json
```

---

## Step 4: Root Cause Analysis

Synthesize all collected evidence to identify and document the root cause.

### Input Files

Read and analyze the following files:
- `/tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/problem.json`
- `/tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/metrics_analysis.json`

### Investigation Output Schema

Create `/tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/investigation.json`:

Only fill the fields for which information is available in the above 3 files.

```json
{
  "investigation_id": "$CURRENT_INVESTIGATION_ID",
  "investigation_timestamp": "ISO-8601 timestamp",
  "status": "completed|in_progress",
  
  "summary": {
    "problem_summary": "Brief description of the problem",
    "root_cause_summary": "Concise explanation of the root cause",
    "confidence_level": "high|medium|low",
    "resolution_status": "identified|mitigated|resolved|unknown"
  },
  
  "impact_assessment": {
    "business_impact": {
      "severity": "critical|high|medium|low",
      "description": "Business-level impact description",
      "affected_users": "Estimated number or percentage",
      "revenue_impact": "Estimated revenue impact if applicable",
      "duration": "Duration of business impact"
    },
    "system_impact": {
      "severity": "critical|high|medium|low",
      "description": "System-level impact description",
      "affected_systems": ["system1", "system2"],
      "cascading_failures": ["downstream service impacts"]
    },
    "service_component_impact": {
      "severity": "critical|high|medium|low",
      "description": "Service/component level impact",
      "components_affected": [{"service": "service1", "components": ["component1", "component2"]}],
      "features_affected": [{"service": "service1", "features": ["feature1", "feature2"]}]
    },
    "resource_impact": {
      "severity": "critical|high|medium|low",
      "description": "Infrastructure resource impact",
      "cpu_impact": "Description if applicable",
      "memory_impact": "Description if applicable",
      "disk_impact": "Description if applicable",
      "network_impact": "Description if applicable"
    },
    "symptoms_observed": {
      "throughput_degradation": "Description if applicable",
      "latency_degradation": "Description if applicable",
      "saturation_degradation": "Description if applicable",
      "error_increase": "Description if applicable"
    }
  },
  
  "evidence": {
    "metrics_evidence": [
      {
        "metric": "http_request_duration_seconds_p99",
        "observation": "P99 latency increased from 200ms to 2000ms",
        "query": "histogram_quantile(0.99, rate(http_request_duration_seconds_bucket{service=\"payment-service\"}[5m]))",
        "timestamp": "ISO-8601 timestamp",
        "significance": "high|medium|low",
        "supports_hypothesis": "Database connection pool exhaustion"
      }
    ],
  },
  "root_cause_reasoning": {
    "metrics_based_reasoning": "...",
    "deductive_reasoning": "...",
    "causal_reasoning": "..."
  },
  "root_cause_identified": "..."
}
```

---

## Resources

### Related Skills

- **metrics_analyzer**: Analyzes relevant metrics from Prometheus and other metrics systems

### Templates

Problem JSON template, metrics analysis template, and investigation report template are available in the `resources/` directory.

---