"""Lightweight code-metrics cross-check.

This script computes lines of code and per-function cyclomatic complexity
using only the standard library, so that the figures can be reproduced
without external tools. It is intended as an independent cross-check of the
official measurements produced by Radon and is NOT a replacement for them in
the thesis evaluation. Run from the project root:

    python tools/metrics.py
"""
import ast
import sys
from pathlib import Path

DECISION_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.With,
    ast.AsyncWith,
    ast.comprehension,
    ast.BoolOp,
    ast.IfExp,
    ast.Assert,
)

EXCLUDED = ("migrations", "tests", "__pycache__", "manage.py", "tools")


def complexity(node):
    """Return the cyclomatic complexity of a function node (McCabe)."""
    score = 1
    for child in ast.walk(node):
        if isinstance(child, ast.BoolOp):
            score += len(child.values) - 1
        elif isinstance(child, DECISION_NODES):
            score += 1
    return score


def analyse_file(path):
    """Return (loc, [(function_name, complexity), ...]) for a file."""
    source = path.read_text(encoding="utf-8")
    loc = sum(1 for line in source.splitlines() if line.strip())
    tree = ast.parse(source)
    functions = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append((node.name, complexity(node)))
    return loc, functions


def is_excluded(path):
    """Return True when a path should be skipped."""
    return any(part in EXCLUDED for part in path.parts)


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    total_loc = 0
    all_cc = []
    worst = (None, 0)
    for path in sorted(root.rglob("*.py")):
        if is_excluded(path):
            continue
        loc, functions = analyse_file(path)
        total_loc += loc
        for name, cc in functions:
            all_cc.append(cc)
            if cc > worst[1]:
                worst = (f"{path}:{name}", cc)
    average = sum(all_cc) / len(all_cc) if all_cc else 0
    print(f"Application source lines (non-blank): {total_loc}")
    print(f"Functions analysed:                   {len(all_cc)}")
    print(f"Average cyclomatic complexity:        {average:.2f}")
    print(f"Maximum cyclomatic complexity:        {worst[1]}  ({worst[0]})")


if __name__ == "__main__":
    main()
