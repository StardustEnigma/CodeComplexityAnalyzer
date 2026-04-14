"""Chart generation for complexity analysis results."""

from __future__ import annotations

import base64
import io
from typing import Dict, List

import matplotlib
matplotlib.use('Agg')  # Required for headless server environments
import matplotlib.pyplot as plt
import seaborn as sns


def _safe_names(functions: List[Dict[str, object]]) -> List[str]:
    return [str(fn["name"])[:24] for fn in functions]


def generate_complexity_bar(functions: List[Dict[str, object]]) -> str | None:
    """Generate bar chart for cyclomatic complexity by function."""
    if not functions:
        return None

    names = _safe_names(functions)
    values = [int(fn["cc"]) for fn in functions]

    plt.figure(figsize=(10, 5))
    plt.bar(names, values, color="#4C72B0")
    plt.title("Cyclomatic Complexity per Function")
    plt.xlabel("Function")
    plt.ylabel("CC Score")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def generate_metrics_heatmap(functions: List[Dict[str, object]]) -> str | None:
    """Generate a heatmap for function metrics (CC, lines, params)."""
    if not functions:
        return None

    names = _safe_names(functions)
    matrix = [
        [int(fn["cc"]), int(fn["line_count"]), int(fn["params"])]
        for fn in functions
    ]

    plt.figure(figsize=(8, max(3, len(functions) * 0.6)))
    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="YlGnBu",
        xticklabels=["CC", "Lines", "Params"],
        yticklabels=names,
        cbar=True,
    )
    plt.title("Function Metrics Heatmap")
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close()
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")

