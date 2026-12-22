"""Read a CSV file and generate a statistical summary report."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from pathlib import Path
import statistics


@dataclass(frozen=True)
class ColumnSummary:
    """Summary statistics for a single CSV column."""

    name: str
    total_rows: int
    missing_count: int
    is_numeric: bool
    numeric_stats: dict[str, float] | None = None
    top_values: list[tuple[str, int]] | None = None


def _try_parse_float(value: str) -> float | None:
    """Parse a numeric string (ignoring commas and currency symbols) or return None."""
    cleaned = value.strip().replace(",", "").lstrip("$€£")
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def analyze_csv(csv_path: Path, top_n: int = 5) -> tuple[int, list[ColumnSummary]]:
    """Read a CSV file and compute per-column statistics."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"No header columns found in {csv_path}")
        fieldnames = list(reader.fieldnames)
        rows = list(reader)

    total_rows = len(rows)
    summaries: list[ColumnSummary] = []

    for col in fieldnames:
        raw_values = [(row.get(col) or "").strip() for row in rows]
        non_empty = [val for val in raw_values if val != ""]
        missing_count = total_rows - len(non_empty)

        parsed_numbers = [_try_parse_float(val) for val in non_empty]
        is_numeric = bool(non_empty) and all(num is not None for num in parsed_numbers)

        if is_numeric:
            nums = [num for num in parsed_numbers if num is not None]
            stats = {
                "count": float(len(nums)),
                "sum": sum(nums),
                "mean": statistics.mean(nums),
                "median": statistics.median(nums),
                "min": min(nums),
                "max": max(nums),
            }
            summaries.append(
                ColumnSummary(
                    name=col,
                    total_rows=total_rows,
                    missing_count=missing_count,
                    is_numeric=True,
                    numeric_stats=stats,
                )
            )
        else:
            counts = Counter(non_empty).most_common(top_n)
            summaries.append(
                ColumnSummary(
                    name=col,
                    total_rows=total_rows,
                    missing_count=missing_count,
                    is_numeric=False,
                    top_values=counts,
                )
            )

    return total_rows, summaries


def format_markdown_report(
    csv_path: Path,
    total_rows: int,
    summaries: list[ColumnSummary],
) -> str:
    """Format column summaries into a clean Markdown report."""
    lines = [
        f"# CSV Summary Report: `{csv_path.name}`",
        "",
        f"- **Total Rows**: {total_rows}",
        f"- **Total Columns**: {len(summaries)}",
        "",
        "## Overview",
        "",
        "| Column | Type | Non-Empty | Missing |",
        "| --- | --- | ---: | ---: |",
    ]

    for col in summaries:
        col_type = "Numeric" if col.is_numeric else "Categorical"
        non_empty = col.total_rows - col.missing_count
        lines.append(
            f"| `{col.name}` | {col_type} | {non_empty} | {col.missing_count} |"
        )

    numeric_cols = [col for col in summaries if col.is_numeric and col.numeric_stats]
    if numeric_cols:
        lines.extend(
            [
                "",
                "## Numeric Columns",
                "",
                "| Column | Sum | Mean | Median | Min | Max |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for col in numeric_cols:
            s = col.numeric_stats or {}
            lines.append(
                f"| `{col.name}` | {s['sum']:,.2f} | {s['mean']:,.2f} | "
                f"{s['median']:,.2f} | {s['min']:,.2f} | {s['max']:,.2f} |"
            )

    categorical_cols = [col for col in summaries if not col.is_numeric]
    if categorical_cols:
        lines.extend(["", "## Categorical Columns (Top Values)", ""])
        for col in categorical_cols:
            top_str = ", ".join(
                f"`{val}` ({count})" for val, count in (col.top_values or [])
            )
            lines.append(f"- **`{col.name}`**: {top_str or 'No values'}")

    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read a CSV file and generate a summary report."
    )
    parser.add_argument("csv_file", type=Path, help="Path to the input CSV file")
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None,
        help="Optional path to write the Markdown report",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Number of top values to show per categorical column",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.csv_file.is_file():
        raise FileNotFoundError(f"CSV file not found: {args.csv_file}")

    total_rows, summaries = analyze_csv(args.csv_file, top_n=args.top)
    report = format_markdown_report(args.csv_file, total_rows, summaries)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(f"Summary report written to {args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
