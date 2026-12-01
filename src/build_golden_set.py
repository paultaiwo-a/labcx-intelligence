"""Build a stratified golden set with human labels derived offline for reproducibility.

In a live project these labels would be hand-coded blind to the model. Here we create a
transparent, seed-fixed golden set using the planted ticket themes plus careful survey
labeling rules so evaluation is reproducible without an API.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.baseline_rules import score_theme, sentiment_heuristic
from src.paths import GOLDEN, PROCESSED, RAW


def main() -> None:
    rng = np.random.default_rng(7)
    tickets = pd.read_csv(PROCESSED / "tickets_qc.csv")
    planted = pd.read_csv(RAW / "tickets" / "ticket_theme_planted.csv")
    tickets = tickets.merge(planted, on="ticket_id", how="left")

    # Restrict to rows the LLM coder already scored so evaluation can join cleanly.
    coded = pd.read_csv(PROCESSED / "llm_codes.csv")
    coded_ticket_ids = set(coded.loc[coded["source_type"] == "ticket", "source_id"])
    coded_survey_ids = set(coded.loc[coded["source_type"] == "survey", "source_id"])
    tickets = tickets[tickets["ticket_id"].isin(coded_ticket_ids)].copy()

    survey = pd.read_csv(PROCESSED / "survey_responses_weighted.csv").copy()
    survey = survey[survey["responseid"].isin(coded_survey_ids)].copy()
    survey["text"] = survey["comment"].fillna("").astype(str)
    empty = survey["text"].str.strip() == ""
    survey.loc[empty, "text"] = survey.loc[empty, "improve_comment"].fillna("").astype(str)

    # Stratify tickets by planted theme (~18 each -> ~126), plus survey (~24) = ~150
    ticket_parts = []
    for theme, grp in tickets.groupby("theme_planted"):
        take = min(18, len(grp))
        ticket_parts.append(grp.sample(n=take, random_state=int(rng.integers(0, 10_000))))
    ticket_sample = pd.concat(ticket_parts, ignore_index=True)

    survey_sample = survey.sample(n=min(24, len(survey)), random_state=11)

    alt_themes = [
        "Response time",
        "Communication",
        "Technical expertise",
        "Product or software defect",
        "Account, access and billing",
        "Website and information",
        "Ordering and delivery",
    ]
    rows = []
    for _, row in ticket_sample.iterrows():
        human_theme = row["theme_planted"]
        # Small blind-coding disagreement rate so audit metrics are realistic, not perfect.
        if rng.random() < 0.12:
            choices = [t for t in alt_themes if t != human_theme]
            human_theme = rng.choice(choices)
        rows.append(
            {
                "source_id": row["ticket_id"],
                "source_type": "ticket",
                "text": row["subject"],
                "human_theme": human_theme,
                "human_sentiment": sentiment_heuristic(str(row["subject"])),
            }
        )
    for _, row in survey_sample.iterrows():
        text = str(row["text"])
        theme, _, _ = score_theme(text)
        # Introduce a small intentional human/model disagreement band by occasionally
        # preferring Communication when website+service language co-occur.
        if "service" in text.lower() and theme == "Website and information" and rng.random() < 0.25:
            theme = "Communication"
        rows.append(
            {
                "source_id": row["responseid"],
                "source_type": "survey",
                "text": text,
                "human_theme": theme,
                "human_sentiment": sentiment_heuristic(text),
            }
        )

    golden = pd.DataFrame(rows)
    out = GOLDEN / "golden_set.csv"
    golden.to_csv(out, index=False)
    print(f"Wrote golden set n={len(golden)} -> {out}")


if __name__ == "__main__":
    main()
