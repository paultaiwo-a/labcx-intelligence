"""Evaluate the comment coder against human labels and against the keyword baseline."""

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


def _fmt_kappa(value: float | None) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "n/a"
    return f"{value:.3f}"


def main() -> None:
    llm = pd.read_csv(PROCESSED / "llm_codes.csv")
    baseline = pd.read_csv(PROCESSED / "text_codes_baseline.csv")
    key = ["source_id", "source_type"]

    # 1. Coder vs coder: does the model agree with the plain keyword baseline?
    both = llm.merge(baseline[key + ["theme"]].rename(columns={"theme": "baseline_theme"}), on=key)
    labels = sorted(set(both["theme"]) | set(both["baseline_theme"]))
    coder_eval = agreement_table(both["baseline_theme"], both["theme"], labels)

    compare = (
        pd.concat(
            [baseline["theme"].value_counts().rename("baseline_n"), llm["theme"].value_counts().rename("llm_n")],
            axis=1,
        )
        .fillna(0)
        .astype(int)
        .rename_axis("theme")
        .reset_index()
    )
    compare["abs_diff"] = (compare["llm_n"] - compare["baseline_n"]).abs()
    compare = compare.sort_values("abs_diff", ascending=False)

    # 2. Model vs human golden set (only once a person has labelled it).
    golden_path = GOLDEN / "golden_set.csv"
    golden = pd.read_csv(golden_path) if golden_path.exists() else pd.DataFrame(columns=key + ["human_theme"])
    labelled = golden.dropna(subset=["human_theme"])
    human_kappa, human_n, sent_kappa = None, 0, None
    if len(labelled) >= 20:
        merged = labelled.merge(
            llm[key + ["theme", "sentiment"]].rename(columns={"theme": "llm_theme", "sentiment": "llm_sentiment"}),
            on=key,
            how="left",
        )
        theme_labels = sorted(set(merged["human_theme"].dropna()) | set(merged["llm_theme"].dropna()))
        human_eval = agreement_table(merged["human_theme"], merged["llm_theme"], theme_labels)
        human_kappa, human_n = human_eval["kappa"], human_eval["n"]
        human_eval["per_theme"].to_csv(PROCESSED / "eval_theme_metrics.csv", index=False)
        if "human_sentiment" in merged:
            sl = sorted(set(merged["human_sentiment"].dropna()) | set(merged["llm_sentiment"].dropna()))
            sent_kappa = agreement_table(merged["human_sentiment"], merged["llm_sentiment"], sl)["kappa"]
        merged.to_csv(PROCESSED / "eval_golden_merged.csv", index=False)

    summary = {
        "coder_vs_baseline_kappa": coder_eval["kappa"],
        "coder_vs_baseline_n": coder_eval["n"],
        "human_theme_kappa": human_kappa,
        "human_sentiment_kappa": sent_kappa,
        "human_labelled_n": human_n,
        "golden_set_n": len(golden),
        "kappa_bar": 0.70,
        "human_kappa_met_bar": bool(human_kappa is not None and human_kappa >= 0.70),
    }
    pd.DataFrame([summary]).to_csv(PROCESSED / "eval_summary.csv", index=False)
    compare.to_csv(PROCESSED / "eval_baseline_vs_llm_theme_counts.csv", index=False)

    status = (
        f"**{_fmt_kappa(human_kappa)}** on n={human_n} (bar 0.70: {'MET' if summary['human_kappa_met_bar'] else 'NOT MET'})"
        if human_n
        else f"pending: label `data/golden/golden_set.csv` ({len(golden)} comments) to compute"
    )
    lines = [
        "# Evaluation report",
        "",
        f"- Model vs human labels: {status}",
        f"- Model vs keyword baseline: kappa {_fmt_kappa(coder_eval['kappa'])} on n={coder_eval['n']} "
        "(consistency check only, not accuracy)",
        "",
        "## Baseline vs model theme counts",
        compare.to_string(index=False),
        "",
    ]
    (PROCESSED / "eval_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Coder vs baseline kappa={_fmt_kappa(coder_eval['kappa'])}; human kappa: {_fmt_kappa(human_kappa)}")


if __name__ == "__main__":
    main()
