"""Shared paths."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "qualtrics" / "labcx_qualtrics_export.csv"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "results" / "figures"

PROCESSED.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)
