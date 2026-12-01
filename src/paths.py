"""Shared paths."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
SYNTHETIC = DATA / "synthetic"
GOLDEN = DATA / "golden"
PROCESSED = DATA / "processed"
SQL_DIR = ROOT / "sql"
PROMPTS = ROOT / "prompts"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
EXPORTS = RESULTS / "exports"

QUALTRICS_RAW = RAW / "qualtrics" / "labcx_qualtrics_export.csv"
TICKETS_RAW = RAW / "tickets" / "support_tickets.csv"
ACCOUNTS_CSV = SYNTHETIC / "accounts.csv"
ORDERS_CSV = SYNTHETIC / "orders.csv"
DUCKDB_PATH = PROCESSED / "labcx.duckdb"

for path in (PROCESSED, FIGURES, EXPORTS, SYNTHETIC, GOLDEN):
    path.mkdir(parents=True, exist_ok=True)
