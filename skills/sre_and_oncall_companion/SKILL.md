---
name: SRE Problem Investigator
description: Investigate and Analyze oncall and SRE problems like Alerts and Incidents to find Root-Cause using Metrics, Logs, Traces etc.
---

# SRE Problem Investigator

A comprehensive skill for conducting investigations to find root-cause of alerts and incidents using metrics, logs, and structured reasoning.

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

## Step 4: Analyze Logs

Invoke the `log_analyzer` skill to identify and analyze relevant logs for errors, exceptions, and patterns correlated with the problem timeline.

### Log Analyzer Invocation

```
Invoke the log_analyzer skill with the following context:

1. Read the problem context from: /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/problem.json

2. Based on the impacted service, identify relevant log signals:
   - Errors/exceptions
   - Timeouts/retries
   - Database errors/exceptions
   - Dependency errors/exceptions

3. If required inputs are missing, ask the user for:
   - Codd Text2SQL namespace (for LogQL query construction)
   - Primary service name (choose from enriched_fields.impacted_services when possible)
   - Time range aligned to the problem timeline

4. Query logs for the selected service(s) and time range, prioritizing correlations with:
   - Error rate increases
   - Exception increases

5. Output analysis to: /tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/logs_analysis.json
```

---

## Step 5: Root Cause Analysis

Synthesize all collected evidence to identify and document the root cause.

### Input Files

Read and analyze the following files:
- `/tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/problem.json`
- `/tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/metrics_analysis.json`
- `/tmp/sre_problem_investigations/$CURRENT_INVESTIGATION_ID/logs_analysis.json`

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
    "system_impact": {
      "severity": "critical|high|medium|low",
      "description": "System-level impact description",
      "affected_systems": ["system1", "system2"],
      "cascading_failures": ["downstream service impacts"]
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
    "logs_evidence": [
      {
        "log": "java.lang.NullPointerException at com.example.PaymentService.processPayment(PaymentService.java:45)",
        "observation": "Payment service is throwing null pointer exception",
        "timestamp": "ISO-8601 timestamp",
        "significance": "high|medium|low",
        "supports_hypothesis": "Payment service is not properly handling the null pointer exception"
      }
    ],
  },
  "root_cause_reasoning": {
    "metrics_based_reasoning": "...",
    "logs_based_reasoning": "...",
  },
  "root_cause_identified": "..."
}
```

---

## Resources

### Related Skills

- **metrics_analyzer**: Analyzes relevant metrics from Prometheus and other metrics systems
- **log_analyzer**: Generates LogQL and queries logs to find errors and exceptions

### Templates

Problem JSON template, metrics analysis template, and investigation report template are available in the `resources/` directory.

---
