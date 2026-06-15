"""Run the backend code measurements in one command and save a report.

Prerequisites: complete step 1 of the README (virtual environment created,
requirements installed). Then, from the bookstore-backend/ directory:

    python run_measurements.py

It runs Radon (cyclomatic complexity, maintainability index, raw size) and
coverage.py + pytest, prints the output, and writes everything to
``measurements_report.txt`` so the figures can be copied into the thesis
tables in Chapter 3.
"""
import subprocess
import sys
from datetime import datetime

APPS = ["accounts", "catalogue", "orders", "recommendations", "analytics", "config"]

STEPS = [
    ("Cyclomatic complexity (Radon cc)", ["radon", "cc", *APPS, "-a", "-s"]),
    ("Maintainability index (Radon mi)", ["radon", "mi", *APPS, "-s"]),
    ("Raw size metrics (Radon raw)", ["radon", "raw", *APPS, "-s"]),
    ("Lightweight cross-check", [sys.executable, "tools/metrics.py"]),
    ("Test coverage run (pytest)", ["coverage", "run", "-m", "pytest"]),
    ("Coverage report", ["coverage", "report", "-m"]),
    ("Coverage XML for SonarQube", ["coverage", "xml"]),
]


def run_step(title, command):
    """Run one measurement command and return its captured output."""
    header = f"\n{'=' * 70}\n{title}\n{'-' * 70}\n"
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=False
        )
        output = result.stdout + result.stderr
    except FileNotFoundError:
        output = (
            f"Command not found: {command[0]}. "
            "Did you activate the virtual environment and install requirements?"
        )
    print(header + output)
    return header + output


def main():
    report = [f"Measurement report generated {datetime.now().isoformat(timespec='seconds')}\n"]
    for title, command in STEPS:
        report.append(run_step(title, command))
    with open("measurements_report.txt", "w", encoding="utf-8") as handle:
        handle.write("\n".join(report))
    print(f"\n{'=' * 70}\nSaved to measurements_report.txt")


if __name__ == "__main__":
    main()
