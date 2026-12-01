"""Evaluate LLM codes against a golden set and compare to the keyword baseline."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, precision_recall_fscore_support

from src.paths import GOLDEN, PROCESSED


def agreement_table(y_true: pd.Series, y_pred: pd.Series, labels: list[str]) -> dict:
    mask = y_true.notna() & y_pred.notna()
    yt, yp = y_true[mask], y_pred[mask]
    if len(yt) == 0 or yt.nunique() < 2 or yp.nunique() < 2:
        kappa = None
    else:
        kappa = float(cohen_kappa_score(yt, yp))
    precision, recall, f1, support = precision_recall_fscore_support(
        yt, yp, labels=labels, average=None, zero_division=0
    )
    per_theme = pd.DataFrame(
        {
            "theme": labels,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": support,
        }
    )
    return {"kappa": kappa, "per_theme": per_theme, "n": int(mask.sum())}


def main() -> None:
    golden_path = GOLDEN / "golden_set.csv"
    if not golden_path.exists():
        raise SystemExit(f"Missing golden set: {golden_path}. Run src.build_golden_set first.")

    golden = pd.read_csv(golden_path)
    llm = pd.read_csv(PROCESSED / "llm_codes.csv")
    baseline = pd.read_csv(PROCESSED / "text_codes_baseline.csv")

    merged = golden.merge(
        llm[["source_id", "source_type", "theme", "sentiment"]].rename(
            columns={"theme": "llm_theme", "sentiment": "llm_sentiment"}
        ),
        on=["source_id", "source_type"],
        how="left",
    ).merge(
        baseline[["source_id", "source_type", "theme"]].rename(columns={"theme": "baseline_theme"}),
        on=["source_id", "source_type"],
        how="left",
    )

    labels = sorted(set(merged["human_theme"].dropna()) | set(merged["llm_theme"].dropna()))
    theme_eval = agreement_table(merged["human_theme"], merged["llm_theme"], labels)
    sent_labels = sorted(set(merged["human_sentiment"].dropna()) | set(merged["llm_sentiment"].dropna()))
    sent_eval = agreement_table(merged["human_sentiment"], merged["llm_sentiment"], sent_labels)

    # Baseline vs LLM theme counts
    compare = (
        pd.concat(
            [
                baseline["theme"].value_counts().rename("baseline_n"),
                llm["theme"].value_counts().rename("llm_n"),
            ],
            axis=1,
        )
        .fillna(0)
        .astype(int)
        .reset_index()
        .rename(columns={"index": "theme"})
    )
    compare["abs_diff"] = (compare["llm_n"] - compare["baseline_n"]).abs()
    compare = compare.sort_values("abs_diff", ascending=False)

    # Fairness-ish split by text length
    merged["text_len_band"] = pd.cut(
        merged["text"].astype(str).str.len(),
        bins=[0, 40, 80, 10_000],
        labels=["short", "medium", "long"],
    )
    fairness_rows = []
    for band, grp in merged.groupby("text_len_band", observed=False):
        valid = grp.dropna(subset=["human_theme", "llm_theme"])
        if len(valid) < 5 or valid["human_theme"].nunique() < 2 or valid["llm_theme"].nunique() < 2:
            continue
        k = float(cohen_kappa_score(valid["human_theme"], valid["llm_theme"]))
        fairness_rows.append({"text_len_band": band, "n": len(valid), "theme_kappa": k})

    def _fmt_kappa(value: float | None) -> str:
        if value is None or (isinstance(value, float) and np.isnan(value)):
            return "n/a"
        return f"{value:.3f}"

    summary = {
        "theme_kappa": theme_eval["kappa"],
        "theme_n": theme_eval["n"],
        "sentiment_kappa": sent_eval["kappa"],
        "sentiment_n": sent_eval["n"],
        "kappa_bar": 0.70,
        "theme_kappa_met_bar": bool(
            theme_eval["kappa"] is not None
            and not (isinstance(theme_eval["kappa"], float) and np.isnan(theme_eval["kappa"]))
            and theme_eval["kappa"] >= 0.70
        ),
    }
    summary_df = pd.DataFrame([summary])
    summary_df.to_csv(PROCESSED / "eval_summary.csv", index=False)
    theme_eval["per_theme"].to_csv(PROCESSED / "eval_theme_metrics.csv", index=False)
    compare.to_csv(PROCESSED / "eval_baseline_vs_llm_theme_counts.csv", index=False)
    pd.DataFrame(fairness_rows).to_csv(PROCESSED / "eval_fairness_by_length.csv", index=False)
    merged.to_csv(PROCESSED / "eval_golden_merged.csv", index=False)

    lines = [
        "# Evaluation report",
        "",
        f"- Theme kappa: **{_fmt_kappa(summary['theme_kappa'])}** on n={summary['theme_n']} (bar 0.70: {'MET' if summary['theme_kappa_met_bar'] else 'NOT MET'})",
        f"- Sentiment kappa: **{_fmt_kappa(summary['sentiment_kappa'])}** on n={summary['sentiment_n']}",
        "",
        "## Largest baseline vs LLM theme count gaps",
        compare.head(10).to_string(index=False),
        "",
    ]
    (PROCESSED / "eval_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Theme kappa={_fmt_kappa(summary['theme_kappa'])}; wrote eval tables")


if __name__ == "__main__":
    main()
