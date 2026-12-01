"""Shared paths."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
GOLDEN = DATA / "golden"
PROCESSED = DATA / "processed"
SQL_DIR = ROOT / "sql"
PROMPTS = ROOT / "prompts"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
EXPORTS = RESULTS / "exports"

QUALTRICS_RAW = RAW / "qualtrics" / "labcx_qualtrics_export.csv"
DUCKDB_PATH = PROCESSED / "labcx.duckdb"

for path in (PROCESSED, FIGURES, EXPORTS, GOLDEN):
    path.mkdir(parents=True, exist_ok=True)
