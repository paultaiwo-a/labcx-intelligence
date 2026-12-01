"""Draw a stratified sample of coded comments for blind human labelling.

The sample is written to data/golden/golden_set.csv with empty human_theme and
human_sentiment columns. A person fills these in using docs/codebook.md without
looking at the model's codes. Labels already entered are kept when the sample is
rebuilt, so re-running the pipeline never wipes human work.
"""

from __future__ import annotations

import pandas as pd

from src.paths import GOLDEN, PROCESSED

PER_STRATUM = 6  # comments per (question, model theme) cell
KEY = ["source_id", "source_type"]


def main() -> None:
    codes = pd.read_csv(PROCESSED / "llm_codes.csv")
    # Shuffle, then take up to PER_STRATUM per cell; the shuffled order also hides model order.
    shuffled = codes.sample(frac=1.0, random_state=7)
    sample = shuffled.groupby(["source_type", "theme"]).head(PER_STRATUM)[KEY + ["text"]]
    sample["human_theme"] = pd.NA
    sample["human_sentiment"] = pd.NA

    out = GOLDEN / "golden_set.csv"
    if out.exists():
        old = pd.read_csv(out)
        if {"human_theme", "human_sentiment"}.issubset(old.columns):
            labelled = old.dropna(subset=["human_theme"])[KEY + ["human_theme", "human_sentiment"]]
            sample = sample.drop(columns=["human_theme", "human_sentiment"]).merge(labelled, on=KEY, how="left")
    sample.to_csv(out, index=False)
    n_labelled = int(sample["human_theme"].notna().sum())
    print(f"Golden set n={len(sample)} ({n_labelled} human-labelled) -> {out}")


if __name__ == "__main__":
    main()
