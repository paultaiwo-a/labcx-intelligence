"""Summary tables, computed on valid responses (quality exclusions removed)."""

from __future__ import annotations

import pandas as pd

from src.ingest_qualtrics import AREAS


def nps(scores: pd.Series) -> float:
    """% promoters (9-10) minus % detractors (0-6)."""
    scores = scores.dropna()
    return ((scores >= 9).mean() - (scores <= 6).mean()) * 100


def headline_kpis(valid: pd.DataFrame) -> pd.Series:
    return pd.Series(
        {
            "responses": len(valid),
            "nps": nps(valid["nps"]),
            "promoters": (valid["nps"] >= 9).mean(),
            "detractors": (valid["nps"] <= 6).mean(),
            "satisfied_overall": (valid["csat"] >= 4).mean(),
            "dissatisfied_overall": (valid["csat"] <= 2).mean(),
            "likely_to_buy_again": (valid["buy_again"] >= 4).mean(),
            "considering_others": valid["considering_others"].isin(["Definitely yes", "Probably yes"]).mean(),
        }
    )


def area_satisfaction(valid: pd.DataFrame) -> pd.DataFrame:
    """Share dissatisfied (1-2), neutral (3) and satisfied (4-5) for each area."""
    rows = {}
    for area in AREAS.values():
        scores = valid[area].dropna()
        rows[area] = {
            "rated": len(scores),
            "dissatisfied": (scores <= 2).mean(),
            "neutral": (scores == 3).mean(),
            "satisfied": (scores >= 4).mean(),
        }
    return pd.DataFrame(rows).T


def key_drivers(valid: pd.DataFrame) -> pd.DataFrame:
    """How closely satisfaction with each area moves with the 0-10 recommend score."""
    areas = list(AREAS.values())
    out = pd.DataFrame(
        {
            "correlation_with_nps": valid[areas].corrwith(valid["nps"]),
            "satisfied": (valid[areas] >= 4).sum() / valid[areas].notna().sum(),
        }
    )
    return out.sort_values("correlation_with_nps", ascending=False)


def comment_themes(comments: pd.DataFrame) -> pd.DataFrame:
    """Share of comments in each theme, for 'what to improve' vs 'what customers value'."""
    counts = pd.crosstab(comments["theme"], comments["group"])
    return counts / counts.sum()
