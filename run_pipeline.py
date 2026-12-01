#!/usr/bin/env python3
"""Rebuild the LabCX Intelligence pipeline from raw inputs."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable

STEPS = [
    ["-m", "src.generate_synthetic"],
    ["-m", "src.ingest_qualtrics"],
    ["-m", "src.ingest_tickets"],
    ["-m", "src.quality_flags"],
    ["-m", "src.bias_check"],
    ["-m", "src.baseline_rules"],
    ["-m", "src.code_comments_llm"],
    ["-m", "src.build_golden_set"],
    ["-m", "src.evaluate"],
    ["-m", "src.run_sql"],
    ["-m", "src.models"],
    ["-m", "src.dashboard"],
]


def main() -> int:
    for args in STEPS:
        print("\n==>", " ".join([PY, *args]))
        proc = subprocess.run([PY, *args], cwd=ROOT)
        if proc.returncode != 0:
            return proc.returncode
    print("\nPipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
