"""Flag data-quality issues in survey responses (never delete rows)."""

from __future__ import annotations

import pandas as pd

from src.ingest_qualtrics import AREA_SLUGS
from src.paths import PROCESSED

# Reasons that remove a response from KPI denominators. Others are flagged only.
EXCLUDE_REASONS = {"partial", "speeder", "failed_attention_check"}


def flag_survey(survey: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    duration = pd.to_numeric(survey["duration_seconds"], errors="coerce")
    median = duration[duration > 0].median()
    # Speeder: under a third of the median completion time (floor of 15 seconds).
    speeder_cut = max(float(median / 3.0), 15.0) if pd.notna(median) else 30.0

    area_cols = list(AREA_SLUGS.values())
    flags = []
    for _, row in survey.iterrows():
        rid = row["responseid"]
        reasons = []
        finished = bool(row.get("finished"))
        progress = row.get("progress")
        if not finished or (pd.notna(progress) and float(progress) < 100):
            reasons.append("partial")
        dur = row.get("duration_seconds")
        if pd.notna(dur) and float(dur) == 0:
            reasons.append("missing_duration")
        elif pd.notna(dur) and float(dur) < speeder_cut:
            reasons.append("speeder")
        check = row.get("attention_check")
        if finished and pd.notna(check) and str(check).strip() != "Satisfied":
            reasons.append("failed_attention_check")
        grid = row[area_cols].dropna()
        if len(grid) >= 6 and grid.nunique() == 1:
            reasons.append("straight_line_grid")
        comments = [
            "" if pd.isna(row.get(c)) else str(row.get(c)).strip().lower()
            for c in ["improve_comment", "nine_ten_comment", "value_comment"]
        ]
        nonempty = [c for c in comments if c]
        if len(nonempty) >= 2 and len(set(nonempty)) == 1:
            reasons.append("repeated_text")
        for reason in reasons:
            flags.append({"responseid": rid, "reason": reason})

    flag_df = pd.DataFrame(flags, columns=["responseid", "reason"])
    exclude_ids = set(flag_df.loc[flag_df["reason"].isin(EXCLUDE_REASONS), "responseid"])

    out = survey.copy()
    out["exclude_from_metrics"] = out["responseid"].isin(exclude_ids)
    reason_map = flag_df.groupby("responseid")["reason"].apply(lambda s: "|".join(sorted(set(s))))
    out["quality_reasons"] = out["responseid"].map(reason_map)
    return out, flag_df


def main() -> None:
    survey = pd.read_csv(PROCESSED / "survey_responses.csv")
    survey_q, flags = flag_survey(survey)
    survey_q.to_csv(PROCESSED / "survey_responses_qc.csv", index=False)
    flags.to_csv(PROCESSED / "survey_quality_flags.csv", index=False)
    counts = flags["reason"].value_counts().to_dict()
    print(f"Survey flags {counts}; excluded {int(survey_q['exclude_from_metrics'].sum())} of {len(survey_q)}")


if __name__ == "__main__":
    main()
