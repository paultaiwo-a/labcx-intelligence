"""Recompute survey NPS from counts — same definition as the pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


def test_nps_matches_hand_counts():
    path = PROCESSED / "survey.csv"
    if not path.exists():
        pytest.skip("Run python -m src.build first")

    df = pd.read_csv(path)
    valid = df[~df["exclude"].astype(bool)]
    nps = pd.to_numeric(valid["nps"], errors="coerce")
    valid_n = len(valid)
    promoters = int((nps >= 9).sum())
    detractors = int((nps <= 6).sum())
    hand_nps = (promoters - detractors) / valid_n * 100

    assert valid_n == 1640
    assert promoters == 812
    assert detractors == 363
    assert round(hand_nps, 1) == 27.4
