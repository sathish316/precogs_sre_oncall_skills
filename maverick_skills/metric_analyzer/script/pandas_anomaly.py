#!/usr/bin/env python3
"""
Metrics Anomaly Detection using IQR (Interquartile Range) Algorithm

This script analyzes time series metrics data to detect anomalies using
statistical methods based on the Interquartile Range.

CSV Input Format: timestamp,value
"""

import argparse
import json
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

import pandas as pd


@dataclass
class AnomalyPoint:
    """Represents a single anomaly detected in the time series."""

    timestamp: str
    value: float
    deviation: str  # 'above' or 'below'


@dataclass
class Statistics:
    """Statistical summary of the analyzed metric."""

    total_points: int
    anomaly_count: int
    anomaly_percentage: float
    mean: float
    std: float
    min: float
    max: float
    q1: float
    q3: float
    iqr: float
    lower_bound: float
    upper_bound: float


@dataclass
class AnalysisResult:
    """Complete analysis result for a metric."""

    metric_name: str
    status: str
    statistics: Optional[Statistics]
    anomalies: list[AnomalyPoint]
    summary: str


def load_timeseries_csv(file_path: str) -> pd.DataFrame:
    """
    Load time series data from CSV file.

    Args:
        file_path: Path to the CSV file with format: timestamp,value

    Returns:
        DataFrame with 'timestamp' and 'value' columns

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file is empty or has invalid data
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    # Read CSV - try with header first, then without
    try:
        df = pd.read_csv(file_path)
        if "timestamp" in df.columns and "value" in df.columns:
            pass  # Already has proper headers
        else:
            # No proper headers, read without header
            df = pd.read_csv(file_path, names=["timestamp", "value"], header=None)
    except pd.errors.EmptyDataError:
        raise ValueError(f"CSV file is empty: {file_path}")

    # Convert value column to numeric
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    # Drop rows with NaN values
    df = df.dropna(subset=["value"])

    if df.empty:
        raise ValueError(f"No valid numeric data found in: {file_path}")

    return df


def calculate_iqr_bounds(
    series: pd.Series, multiplier: float = 1.5
) -> tuple[float, float, float, float, float]:
    """
    Calculate IQR-based bounds for anomaly detection.

    Args:
        series: Pandas Series of numeric values
        multiplier: IQR multiplier for bounds (default 1.5 for standard outliers)

    Returns:
        Tuple of (Q1, Q3, IQR, lower_bound, upper_bound)
    """
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - multiplier * iqr
    upper_bound = q3 + multiplier * iqr

    return q1, q3, iqr, lower_bound, upper_bound


def detect_anomalies(
    df: pd.DataFrame, lower_bound: float, upper_bound: float
) -> pd.DataFrame:
    """
    Detect anomalies in the time series data.

    Args:
        df: DataFrame with 'timestamp' and 'value' columns
        lower_bound: Lower threshold for normal values
        upper_bound: Upper threshold for normal values

    Returns:
        DataFrame with anomalies (rows where value is outside bounds)
    """
    mask = (df["value"] < lower_bound) | (df["value"] > upper_bound)
    return df[mask].copy()


def analyze_metric(
    df: pd.DataFrame, metric_name: str, iqr_multiplier: float = 1.5
) -> AnalysisResult:
    """
    Perform complete anomaly analysis on a metric.

    Args:
        df: DataFrame with 'timestamp' and 'value' columns
        metric_name: Name of the metric being analyzed
        iqr_multiplier: IQR multiplier for bounds calculation

    Returns:
        AnalysisResult containing statistics and detected anomalies
    """
    values = df["value"]

    # Calculate IQR bounds
    q1, q3, iqr, lower_bound, upper_bound = calculate_iqr_bounds(values, iqr_multiplier)

    # Detect anomalies
    anomalies_df = detect_anomalies(df, lower_bound, upper_bound)

    # Build statistics
    stats = Statistics(
        total_points=len(df),
        anomaly_count=len(anomalies_df),
        anomaly_percentage=round(len(anomalies_df) / len(df) * 100, 2)
        if len(df) > 0
        else 0,
        mean=round(values.mean(), 4),
        std=round(values.std(), 4),
        min=round(values.min(), 4),
        max=round(values.max(), 4),
        q1=round(q1, 4),
        q3=round(q3, 4),
        iqr=round(iqr, 4),
        lower_bound=round(lower_bound, 4),
        upper_bound=round(upper_bound, 4),
    )

    # Build anomaly list
    anomaly_points = []
    for _, row in anomalies_df.iterrows():
        deviation = "below" if row["value"] < lower_bound else "above"
        anomaly_points.append(
            AnomalyPoint(
                timestamp=str(row["timestamp"]),
                value=round(row["value"], 4),
                deviation=deviation,
            )
        )

    summary = f"Found {len(anomaly_points)} anomalies out of {len(df)} data points ({stats.anomaly_percentage}%)"

    return AnalysisResult(
        metric_name=metric_name,
        status="success",
        statistics=stats,
        anomalies=anomaly_points,
        summary=summary,
    )


def format_output(result: AnalysisResult, output_format: str = "full") -> dict:
    """
    Format the analysis result for output.

    Args:
        result: AnalysisResult from analyze_metric
        output_format: 'full' for complete output, 'spec' for SPEC.md format

    Returns:
        Dictionary ready for JSON serialization
    """
    if output_format == "spec":
        # Format as specified in SPEC.md for metrics_analysis.json
        return {
            "metrics_analysis": {
                result.metric_name: {
                    "analysis": result.summary,
                    "statistics": asdict(result.statistics)
                    if result.statistics
                    else {},
                    "anomalies": [asdict(a) for a in result.anomalies],
                }
            }
        }
    else:
        # Full output format
        return {
            "metric_name": result.metric_name,
            "status": result.status,
            "statistics": asdict(result.statistics) if result.statistics else {},
            "anomalies": [asdict(a) for a in result.anomalies],
            "summary": result.summary,
        }


def save_output(data: dict, output_file: str) -> None:
    """
    Save analysis results to a JSON file.

    Args:
        data: Dictionary to save
        output_file: Path to output file
    """
    path = Path(output_file)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def merge_with_existing(new_data: dict, output_file: str) -> dict:
    """
    Merge new analysis results with existing metrics_analysis.json.

    Args:
        new_data: New analysis data in spec format
        output_file: Path to existing output file

    Returns:
        Merged dictionary
    """
    path = Path(output_file)

    if path.exists():
        try:
            with open(path, "r") as f:
                existing = json.load(f)

            # Merge metrics_analysis
            if "metrics_analysis" in existing and "metrics_analysis" in new_data:
                existing["metrics_analysis"].update(new_data["metrics_analysis"])
                return existing
        except (json.JSONDecodeError, KeyError):
            pass

    return new_data


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Analyze time series metrics for anomalies using IQR algorithm",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -m cpu_usage -i cpu_usage.csv
  %(prog)s -m http_requests -i metrics.csv -o analysis.json
  %(prog)s -m latency -i latency.csv -o /tmp/analysis.json --iqr-multiplier 2.0 --format spec --merge
        """,
    )

    parser.add_argument(
        "-m", "--metric-name", required=True, help="Name of the metric being analyzed"
    )

    parser.add_argument(
        "-i",
        "--input-file",
        required=True,
        help="Path to input CSV file (format: timestamp,value)",
    )

    parser.add_argument(
        "-o", "--output-file", help="Path to output JSON file (default: stdout)"
    )

    parser.add_argument(
        "--iqr-multiplier",
        type=float,
        default=1.5,
        help="IQR multiplier for anomaly bounds (default: 1.5)",
    )

    parser.add_argument(
        "--format",
        choices=["full", "spec"],
        default="full",
        help='Output format: "full" for detailed output, "spec" for SPEC.md format (default: full)',
    )

    parser.add_argument(
        "--merge",
        action="store_true",
        help="Merge results with existing output file (only works with --format spec)",
    )

    return parser.parse_args()


def main() -> int:
    """Main entry point."""
    args = parse_args()

    try:
        # Load data
        df = load_timeseries_csv(args.input_file)

        # Analyze
        result = analyze_metric(df, args.metric_name, args.iqr_multiplier)

        # Format output
        output_data = format_output(result, args.format)

        # Handle merge if requested
        if args.merge and args.output_file and args.format == "spec":
            output_data = merge_with_existing(output_data, args.output_file)

        # Output
        if args.output_file:
            save_output(output_data, args.output_file)
            print(f"Analysis saved to: {args.output_file}")
        else:
            print(json.dumps(output_data, indent=2))

        return 0

    except FileNotFoundError as e:
        print(json.dumps({"status": "error", "message": str(e)}), file=sys.stderr)
        return 1
    except ValueError as e:
        print(json.dumps({"status": "error", "message": str(e)}), file=sys.stderr)
        return 1
    except Exception as e:
        print(
            json.dumps({"status": "error", "message": f"Unexpected error: {e}"}),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
