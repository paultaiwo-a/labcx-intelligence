"""Non-response check: do people who dropped out answer the early questions differently?"""

from __future__ import annotations

import pandas as pd

from src.paths import PROCESSED


def _nps(scores: pd.Series) -> float | None:
    scores = scores.dropna()
    if scores.empty:
        return None
    return float(((scores >= 9).mean() - (scores <= 6).mean()) * 100)


def partial_vs_complete(survey: pd.DataFrame) -> pd.DataFrame:
    df = survey.copy()
    df["group"] = df["finished"].map({True: "completed", False: "dropped out"})
    rows = []
    for group, grp in df.groupby("group"):
        rows.append(
            {
                "group": group,
                "n": len(grp),
                "nps": _nps(grp["nps"]),
                "avg_csat": grp["csat"].mean(),
                "share_dissatisfied": (grp["csat"] <= 2).mean() if grp["csat"].notna().any() else None,
            }
        )
    return pd.DataFrame(rows)


def profile_mix(survey: pd.DataFrame) -> pd.DataFrame:
    """Share of each profile answer among completed vs dropped-out responses."""
    rows = []
    for col in ["org_type", "region", "role", "tenure"]:
        tab = pd.crosstab(survey[col], survey["finished"], normalize="columns")
        for level, r in tab.iterrows():
            rows.append(
                {
                    "dimension": col,
                    "level": level,
                    "share_completed": r.get(True),
                    "share_dropped": r.get(False),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    survey = pd.read_csv(PROCESSED / "survey_responses_qc.csv")
    partial_vs_complete(survey).to_csv(PROCESSED / "bias_partial_vs_complete.csv", index=False)
    profile_mix(survey).to_csv(PROCESSED / "bias_profile_mix.csv", index=False)
    print("Wrote non-response checks")


if __name__ == "__main__":
    main()
