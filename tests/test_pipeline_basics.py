"""Lightweight governance tests for survey KPIs, quality flags, and coded themes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.baseline_rules import THEMES, sentiment_heuristic, score_theme

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


@pytest.fixture(scope="module")
def require_processed():
    needed = [
        "fact_survey_response.csv",
        "text_codes.csv",
        "mart_cx_kpis.csv",
        "audit_survey_reconcile.csv",
        "audit_value_ranges.csv",
    ]
    missing = [n for n in needed if not (PROCESSED / n).exists()]
    if missing:
        pytest.skip(f"Processed outputs missing ({missing}); run the pipeline first")


def test_survey_value_ranges(require_processed):
    audit = pd.read_csv(PROCESSED / "audit_value_ranges.csv").iloc[0]
    assert audit["nps_oob"] == 0
    assert audit["csat_oob"] == 0
    assert audit["ces_oob"] == 0
    assert audit["orphan_text_codes"] == 0


def test_survey_reconcile(require_processed):
    audit = pd.read_csv(PROCESSED / "audit_survey_reconcile.csv")
    assert bool(audit.loc[0, "raw_equals_valid_plus_flagged"])


def test_partials_excluded(require_processed):
    df = pd.read_csv(PROCESSED / "fact_survey_response.csv")
    partial = df["quality_reasons"].fillna("").str.contains("partial")
    assert df.loc[partial, "exclude_from_metrics"].all()


def test_nps_matches_definition(require_processed):
    df = pd.read_csv(PROCESSED / "fact_survey_response.csv")
    valid = df[~df["exclude_from_metrics"]]
    expected = ((valid["nps"] >= 9).mean() - (valid["nps"] <= 6).mean()) * 100
    kpi = pd.read_csv(PROCESSED / "mart_cx_kpis.csv").loc[0, "nps"]
    assert abs(kpi - expected) < 1e-9


def test_theme_vocabulary(require_processed):
    codes = pd.read_csv(PROCESSED / "text_codes.csv")
    assert set(codes["theme"]).issubset(set(THEMES))


@pytest.mark.parametrize(
    "text, theme",
    [
        ("Vials from the last order had cracked caps.", "Product quality and reliability"),
        ("Firmware update broke our method files.", "Software and firmware"),
        ("Had to escalate twice before reaching someone who understood the instrument.", "Technical support expertise"),
        ("Waited 9 days for a reply on a simple question.", "Speed of response"),
        ("Different reps gave me different answers about the same order.", "Communication and updates"),
        ("Shipment arrived damaged and the replacement was slow.", "Ordering and delivery"),
        ("Contract pricing isn't applied when I order online.", "Pricing and value"),
        ("Product pages don't show stock or lead time.", "Website and documentation"),
        ("The engineer replaced the wrong part and had to come back.", "Service and repair"),
    ],
)
def test_codebook_examples(text, theme):
    assert score_theme(text)[0] == theme


def test_sentiment_ignores_stock_openers():
    assert sentiment_heuristic("Overall great. Waited 9 days for a reply on a simple question.") == "negative"
    assert sentiment_heuristic("Generally good, but a batch of columns gave inconsistent retention times.") == "negative"
    assert sentiment_heuristic("Happy customer. Very consistent consumables, batch after batch.") == "positive"
