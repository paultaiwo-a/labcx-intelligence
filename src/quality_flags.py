"""Flag low-quality responses. Rows are never deleted, only marked."""

from __future__ import annotations

import pandas as pd

from src.ingest_qualtrics import AREAS


def add_quality_flags(survey: pd.DataFrame) -> pd.DataFrame:
    out = survey.copy()
    median = out["duration_seconds"].median()

    # Excluded from the scores
    out["partial"] = ~out["finished"]
    out["speeder"] = out["duration_seconds"] < median / 3
    out["failed_attention_check"] = out["finished"] & (out["attention_check"] != "Satisfied")
    out["exclude"] = out["partial"] | out["speeder"] | out["failed_attention_check"]

    # Flagged only: same answer for every area that was rated (6 or more)
    grid = out[list(AREAS.values())]
    out["straight_line"] = (grid.count(axis=1) >= 6) & (grid.nunique(axis=1) == 1)
    return out
