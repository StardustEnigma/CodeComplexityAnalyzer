"""Simple run-history logging for analysis executions."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any


def append_history_log(log_path: Path, result: dict[str, Any], source_type: str) -> None:
    """Append one run summary line to history.log."""
    summary = result["summary"]
    line = (
        f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
        f"source={source_type} "
        f"file={result['source_name']} "
        f"score={summary['quality_score']} "
        f"functions={summary['functions_found']} "
        f"issues={len(result['issues'])}\n"
    )

    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(line)
