"""Core static analysis logic for Python code complexity."""

from __future__ import annotations

import ast
from functools import reduce
from typing import Dict, List

import numpy as np

from exceptions import AnalysisExecutionError, EmptyInputError


class _CyclomaticVisitor(ast.NodeVisitor):
    """Simple AST visitor to estimate cyclomatic complexity."""

    def __init__(self) -> None:
        self.complexity = 1

    def _increase(self, value: int = 1) -> None:
        self.complexity += value

    def visit_If(self, node: ast.If) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> None:  # noqa: N802
        self._increase(max(0, len(node.values) - 1))
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)

    def visit_comprehension(self, node: ast.comprehension) -> None:  # noqa: N802
        self._increase()
        self.generic_visit(node)


class CodeAnalyzer:
    """Analyze Python source code quality without executing it."""

    def __init__(self, source_code: str, source_name: str = "<input>") -> None:
        self.source_code = source_code
        self.source_name = source_name
        self.tree: ast.Module | None = None

    def _parse(self) -> ast.Module:
        if self.tree is not None:
            return self.tree
        try:
            self.tree = ast.parse(self.source_code)
            return self.tree
        except SyntaxError as exc:
            raise AnalysisExecutionError(f"Syntax error in source: {exc}") from exc

    def analyze_lines(self) -> Dict[str, float]:
        lines = self.source_code.splitlines()
        total = len(lines)
        blank = sum(1 for line in lines if not line.strip())
        comment = sum(1 for line in lines if line.strip().startswith("#"))
        code = total - blank - comment
        comment_ratio = (comment / total * 100.0) if total else 0.0

        return {
            "total_lines": total,
            "code_lines": code,
            "comment_lines": comment,
            "blank_lines": blank,
            "comment_ratio": round(comment_ratio, 2),
        }

    def _qualified_name(self, node: ast.AST, parents: Dict[ast.AST, ast.AST]) -> str:
        names: List[str] = []
        current = node
        while current in parents:
            if isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names.append(current.name)
            current = parents[current]
        names.reverse()
        return ".".join(names) if names else getattr(node, "name", "<unknown>")

    def extract_functions(self) -> List[Dict[str, int | str]]:
        tree = self._parse()
        parents: Dict[ast.AST, ast.AST] = {}
        for parent in ast.walk(tree):
            for child in ast.iter_child_nodes(parent):
                parents[child] = parent

        functions: List[Dict[str, int | str]] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                start = getattr(node, "lineno", 0)
                end = getattr(node, "end_lineno", start)
                positional = len(node.args.args)
                kwonly = len(node.args.kwonlyargs)
                posonly = len(getattr(node.args, "posonlyargs", []))
                params = positional + kwonly + posonly
                if node.args.vararg:
                    params += 1
                if node.args.kwarg:
                    params += 1

                functions.append(
                    {
                        "name": self._qualified_name(node, parents),
                        "simple_name": node.name,
                        "start_line": start,
                        "end_line": end,
                        "line_count": max(1, end - start + 1),
                        "params": params,
                    }
                )

        return sorted(functions, key=lambda item: int(item["start_line"]))

    def _build_function_map(self) -> Dict[str, ast.AST]:
        tree = self._parse()
        fn_map: Dict[str, ast.AST] = {}
        parents: Dict[ast.AST, ast.AST] = {}
        for parent in ast.walk(tree):
            for child in ast.iter_child_nodes(parent):
                parents[child] = parent

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn_map[self._qualified_name(node, parents)] = node
        return fn_map

    @staticmethod
    def _complexity_rating(cc: int) -> str:
        if cc >= 8:
            return "High"
        if cc >= 4:
            return "Medium"
        return "Low"

    def compute_cyclomatic_complexity(
        self, functions: List[Dict[str, int | str]]
    ) -> List[Dict[str, int | str]]:
        fn_map = self._build_function_map()
        for fn in functions:
            visitor = _CyclomaticVisitor()
            node = fn_map.get(str(fn["name"]))
            if node is not None:
                visitor.visit(node)
            fn["cc"] = visitor.complexity
            fn["rating"] = self._complexity_rating(visitor.complexity)
        return functions

    def _class_count(self) -> int:
        tree = self._parse()
        return sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))

    def _has_bare_except(self) -> bool:
        tree = self._parse()
        return any(
            isinstance(node, ast.ExceptHandler) and node.type is None
            for node in ast.walk(tree)
        )

    def _has_global_usage(self) -> bool:
        tree = self._parse()
        return any(isinstance(node, ast.Global) for node in ast.walk(tree))

    def _has_range_len_pattern(self) -> bool:
        tree = self._parse()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "range":
                if not node.args:
                    continue
                first = node.args[0]
                if (
                    isinstance(first, ast.Call)
                    and isinstance(first.func, ast.Name)
                    and first.func.id == "len"
                ):
                    return True
        return False

    def _mutable_globals(self) -> List[str]:
        tree = self._parse()
        mutable_globals: List[str] = []
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Dict, ast.Set)):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        mutable_globals.append(target.id)
        return mutable_globals

    def detect_issues(
        self, line_metrics: Dict[str, float], functions: List[Dict[str, int | str]]
    ) -> List[str]:
        issues: List[str] = []

        if self._has_bare_except():
            issues.append("[ERROR] Bare except clause detected - catch specific exception types")

        if self._has_global_usage():
            issues.append("[WARN] global keyword usage detected")

        globals_found = self._mutable_globals()
        for name in globals_found:
            issues.append(f"[WARN] Mutable global variable '{name}' detected")

        if self._has_range_len_pattern():
            issues.append("[STYLE] range(len(x)) detected - prefer enumerate(x)")

        for fn in functions:
            if int(fn.get("params", 0)) > 5:
                issues.append(
                    f"[WARN] {fn['name']} has too many parameters ({fn['params']})"
                )
            if int(fn.get("cc", 1)) >= 8:
                issues.append(f"[WARN] {fn['name']} has high cyclomatic complexity (CC={fn['cc']})")

        if line_metrics.get("comment_ratio", 0.0) < 10.0:
            issues.append("[DOCS] Comment ratio below 10% - add comments/docstrings")

        return issues

    def compute_numpy_stats(self, functions: List[Dict[str, int | str]]) -> Dict[str, object]:
        cc_values = np.array([int(fn.get("cc", 0)) for fn in functions], dtype=float)
        if cc_values.size == 0:
            return {"mean_cc": 0.0, "std_cc": 0.0, "p90_cc": 0.0, "outliers": []}

        mean_cc = float(np.mean(cc_values))
        std_cc = float(np.std(cc_values))
        p90_cc = float(np.percentile(cc_values, 90))

        outliers = [
            f"{fn['name']} (CC={fn['cc']})"
            for fn in functions
            if float(fn.get("cc", 0)) > p90_cc
        ]

        return {
            "mean_cc": round(mean_cc, 2),
            "std_cc": round(std_cc, 2),
            "p90_cc": round(p90_cc, 2),
            "outliers": outliers,
        }

    def compute_quality_score(
        self,
        line_metrics: Dict[str, float],
        functions: List[Dict[str, int | str]],
        issues: List[str],
    ) -> int:
        complexity_penalty = sum(max(0, int(fn.get("cc", 1)) - 3) for fn in functions)
        penalties = [
            min(30, len(issues) * 4),
            min(25, complexity_penalty * 2),
            10 if line_metrics.get("comment_ratio", 0.0) < 10.0 else 0,
        ]
        total_penalty = reduce(lambda acc, p: acc + p, penalties, 0)
        return max(0, min(100, 100 - total_penalty))

    @staticmethod
    def quality_label(score: int) -> str:
        if score >= 85:
            return "Excellent"
        if score >= 70:
            return "Good"
        if score >= 50:
            return "Fair"
        return "Poor"

    def analyze(self) -> Dict[str, object]:
        if not self.source_code or not self.source_code.strip():
            raise EmptyInputError("No source code provided for analysis")

        line_metrics = self.analyze_lines()
        functions = self.extract_functions()
        functions = self.compute_cyclomatic_complexity(functions)
        numpy_stats = self.compute_numpy_stats(functions)
        issues = self.detect_issues(line_metrics, functions)
        quality_score = self.compute_quality_score(line_metrics, functions, issues)

        summary: Dict[str, object] = {
            **line_metrics,
            "functions_found": len(functions),
            "classes_found": self._class_count(),
            "quality_score": quality_score,
            "quality_label": self.quality_label(quality_score),
        }

        return {
            "source_name": self.source_name,
            "summary": summary,
            "functions": functions,
            "numpy_stats": numpy_stats,
            "issues": issues,
            "quality_score": quality_score,
            "quality_label": self.quality_label(quality_score),
        }

