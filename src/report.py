from pathlib import Path


def write_report(analysis: dict, output_path: str | Path) -> None:
    """Write the analysis results to a Markdown report."""
    lines = [
        "# Data Analysis Report",
        "",
        f"- Rows analyzed: {analysis['rows']}",
        f"- Columns analyzed: {analysis['columns']}",
        "",
        "## Summary statistics",
        "",
    ]
    if analysis["statistics"]:
        lines.extend(
            [
                "| Column | Mean | Median | Min | Max | Std |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for column, values in analysis["statistics"].items():
            formatted = [
                "N/A" if value != value else f"{value:.4g}"
                for value in values.values()
            ]
            lines.append(f"| {column} | " + " | ".join(formatted) + " |")
    else:
        lines.append("No numeric columns were available.")

    lines.extend(["", "## Missing values", ""])
    if analysis["missing"]:
        lines.extend(["| Column | Missing | Percent |", "| --- | ---: | ---: |"])
        for column, values in analysis["missing"].items():
            lines.append(
                f"| {column} | {values['count']} | {values['percent']:.2f}% |"
            )
    else:
        lines.append("No columns were available.")

    lines.extend(["", "## IQR outliers", ""])
    if analysis["outliers"]:
        for column, count in analysis["outliers"].items():
            lines.append(f"- {column}: {count}")
    else:
        lines.append("No numeric columns were available.")

    lines.extend(["", "## Charts", ""])
    if analysis["charts"]:
        lines.extend(f"- [{chart}]({chart})" for chart in analysis["charts"])
    else:
        lines.append("No charts were generated.")

    Path(output_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
