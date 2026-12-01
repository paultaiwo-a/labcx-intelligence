"""Ingest support tickets into a tidy operational table."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

from src.paths import PROCESSED, TICKETS_RAW


def file_checksum(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ingest_tickets(path: Path = TICKETS_RAW) -> pd.DataFrame:
    df = pd.read_csv(path)
    before = len(df)
    df = df.drop_duplicates(subset=["ticket_id"], keep="first")
    df["opened_at"] = pd.to_datetime(df["opened_at"], errors="coerce")
    df["resolved_at"] = pd.to_datetime(df["resolved_at"], errors="coerce")
    df["is_resolved"] = df["resolved_at"].notna()
    df["resolution_hours"] = (
        (df["resolved_at"] - df["opened_at"]).dt.total_seconds() / 3600.0
    )
    df["csat"] = pd.to_numeric(df["csat"], errors="coerce")
    df["first_response_min"] = pd.to_numeric(df["first_response_min"], errors="coerce")
    df["source_file"] = path.name
    df["source_checksum"] = file_checksum(path)
    df["rows_in_source"] = before
    return df


def main() -> None:
    tickets = ingest_tickets()
    out = PROCESSED / "tickets.csv"
    tickets.to_csv(out, index=False)
    print(f"Wrote {len(tickets)} tickets -> {out}")


if __name__ == "__main__":
    main()
