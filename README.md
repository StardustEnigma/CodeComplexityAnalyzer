# Code Complexity Analyzer

Static analyzer for Python code quality that does not execute source code. It provides line metrics, function-level cyclomatic complexity, issue detection, NumPy statistics, charts, and a text report.

## Project Structure

- `main.py` - Interactive CLI and end-to-end orchestration
- `analyzer.py` - Core static analysis engine
- `visualizer.py` - Complexity bar chart + metrics heatmap
- `file_handler.py` - Local file I/O and report rendering/writing
- `github_fetcher.py` - GitHub URL normalization and source fetch
- `logger.py` - Run history append to `reports/history.log`
- `exceptions.py` - Custom exception classes
- `sample.py` - Intentionally messy demo file

Generated output:

- `reports/report.txt`
- `reports/history.log`
- `charts/complexity_bar.png`
- `charts/metrics_heatmap.png`

## Requirements

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

Choose one input method:

1. Paste code (type `END` on a new line to finish)
2. Local Python file path
3. GitHub `.py` file URL

## Demo Quick Run (Local File)

```bash
python main.py
```

Then choose option `2` and enter:

```text
sample.py
```

## Notes

- The analyzer is AST-based and does not execute code.
- Charts are skipped only when no functions are found.
- All user-facing errors are handled with clean messages.
