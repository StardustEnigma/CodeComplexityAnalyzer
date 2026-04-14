"""File I/O helpers and report generation for the analyzer."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, List

from exceptions import FileReadError, ReportWriteError, UnsupportedFileTypeError


def ensure_output_directories(base_dir: Path | None = None) -> Dict[str, Path]:
    """Create output folders and return their paths."""
    root = base_dir or Path.cwd()
    reports_dir = root / "reports"
    charts_dir = root / "charts"
    reports_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)
    return {"reports": reports_dir, "charts": charts_dir}


def read_local_python_file(path_text: str) -> str:
    """Read a local Python file with encoding fallback."""
    path = Path(path_text).expanduser()
    if path.suffix.lower() != ".py":
        raise UnsupportedFileTypeError("Only .py files are supported")
    if not path.exists() or not path.is_file():
        raise FileReadError(f"File not found: {path}")

    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            return path.read_text(encoding="latin-1")
        except Exception as exc:
            raise FileReadError(f"Unable to read file: {path}") from exc


def _build_function_table(functions: List[Dict[str, object]]) -> str:
    if not functions:
        return "No functions found in source.\n"

    rows = ["Function                      Lines   CC    Params  Rating"]
    rows.append("------------------------------------------------------------")
    for fn in functions:
        rows.append(
            f"{str(fn['name'])[:28]:<28}  {int(fn['line_count']):>5}   {int(fn['cc']):>2}    {int(fn['params']):>3}    {str(fn['rating']):<6}"
        )
    return "\n".join(rows) + "\n"


def render_report(
    result: Dict[str, object],
    source_type: str,
    chart_paths: List[str] | None = None,
) -> str:
    """Render a formatted text report from analysis output."""
    chart_paths = chart_paths or []
    summary = result["summary"]
    stats = result["numpy_stats"]
    issues = result["issues"]
    functions = result["functions"]

    header = [
        "=" * 60,
        "  CODE COMPLEXITY ANALYZER - REPORT",
        f"  File    : {result['source_name']}",
        f"  Source  : {source_type}",
        f"  Date    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 60,
        "",
        "SUMMARY METRICS",
        "---------------",
        f"Total Lines        : {summary['total_lines']}",
        f"Code Lines         : {summary['code_lines']}",
        f"Comment Lines      : {summary['comment_lines']}",
        f"Blank Lines        : {summary['blank_lines']}",
        f"Comment Ratio      : {summary['comment_ratio']}%",
        f"Functions Found    : {summary['functions_found']}",
        f"Classes Found      : {summary['classes_found']}",
        f"Quality Score      : {summary['quality_score']} / 100  [{summary['quality_label']}]",
        "",
        "NUMPY STATISTICS (Cyclomatic Complexity)",
        "-----------------------------------------",
        f"Mean CC            : {stats['mean_cc']}",
        f"Std Deviation      : {stats['std_cc']}",
        f"90th Percentile    : {stats['p90_cc']}",
        "Outlier Functions  : "
        + (", ".join(stats["outliers"]) if stats["outliers"] else "None"),
        "",
        "FUNCTION BREAKDOWN",
        "------------------",
        _build_function_table(functions),
        "ISSUES DETECTED",
        "---------------",
    ]

    if issues:
        header.extend(issues)
    else:
        header.append("No major issues detected.")

    header.extend(["", "CHARTS SAVED", "------------"])
    if chart_paths:
        header.extend([f"  {path}" for path in chart_paths])
    else:
        header.append("  No charts generated")

    header.extend(
        [
            "",
            "=" * 60,
            "  Report saved to : reports/report.txt",
            "  Run logged to   : reports/history.log",
            "=" * 60,
        ]
    )

    return "\n".join(header) + "\n"


def write_report(report_text: str, report_path: Path) -> None:
    """Write report text to the target file."""
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report_text, encoding="utf-8")
    except Exception as exc:
        raise ReportWriteError(f"Could not write report to {report_path}") from exc

