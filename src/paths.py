"""Shared filesystem paths for the LabCX Intelligence pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
SYNTHETIC = DATA / "synthetic"
GOLDEN = DATA / "golden"
PROCESSED = DATA / "processed"
SQL_DIR = ROOT / "sql"
PROMPTS = ROOT / "prompts"
FIGURES = ROOT / "dashboard" / "figures"

QUALTRICS_RAW = RAW / "qualtrics" / "labcx_qualtrics_export.csv"
TICKETS_RAW = RAW / "tickets" / "support_tickets.csv"
ACCOUNTS_CSV = SYNTHETIC / "accounts.csv"
ORDERS_CSV = SYNTHETIC / "orders.csv"
DUCKDB_PATH = PROCESSED / "labcx.duckdb"

for path in (PROCESSED, FIGURES, SYNTHETIC, GOLDEN):
    path.mkdir(parents=True, exist_ok=True)
