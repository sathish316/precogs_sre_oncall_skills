#!/bin/bash
# Wrapper script for pandas_anomaly.py
# Usage: ./pandas_anomaly.sh <csv_file_path> [metric_name] [output_file]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -z "$1" ]; then
    echo "Usage: $0 <csv_file_path> [metric_name] [output_file]"
    exit 1
fi

CSV_FILE="$1"
METRIC_NAME="${2:-$(basename "$CSV_FILE" .csv)}"
OUTPUT_FILE="$3"

if [ -n "$OUTPUT_FILE" ]; then
    python3 "$SCRIPT_DIR/pandas_anomaly.py" -m "$METRIC_NAME" -i "$CSV_FILE" -o "$OUTPUT_FILE" --format spec --merge
else
    python3 "$SCRIPT_DIR/pandas_anomaly.py" -m "$METRIC_NAME" -i "$CSV_FILE"
fi
