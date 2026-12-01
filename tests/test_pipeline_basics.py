"""Lightweight governance tests for KPIs, joins, and coded themes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


@pytest.fixture(scope="module")
def require_processed():
    needed = [
        "fact_ticket.csv",
        "fact_survey_response.csv",
        "mart_account_ops.csv",
        "dim_account.csv",
        "text_codes.csv",
        "audit_survey_reconcile.csv",
        "audit_join_rowcounts.csv",
    ]
    missing = [n for n in needed if not (PROCESSED / n).exists()]
    if missing:
        pytest.skip(f"Processed outputs missing ({missing}); run the pipeline first")


def test_ticket_csat_range(require_processed):
    df = pd.read_csv(PROCESSED / "fact_ticket.csv")
    rated = df["csat"].dropna()
    assert rated.between(1, 5).all()


def test_survey_nps_range(require_processed):
    df = pd.read_csv(PROCESSED / "fact_survey_response.csv")
    nps = df["nps"].dropna()
    assert nps.between(0, 10).all()


def test_account_grain_preserved(require_processed):
    audit = pd.read_csv(PROCESSED / "audit_join_rowcounts.csv")
    assert bool(audit.loc[0, "account_grain_preserved"])


def test_survey_reconcile(require_processed):
    audit = pd.read_csv(PROCESSED / "audit_survey_reconcile.csv")
    assert bool(audit.loc[0, "raw_equals_valid_plus_flagged"])


def test_theme_vocabulary(require_processed):
    allowed = {
        "Response time",
        "Communication",
        "Technical expertise",
        "Product or software defect",
        "Account, access and billing",
        "Website and information",
        "Ordering and delivery",
        "Other",
    }
    codes = pd.read_csv(PROCESSED / "text_codes.csv")
    assert set(codes["theme"]).issubset(allowed)
