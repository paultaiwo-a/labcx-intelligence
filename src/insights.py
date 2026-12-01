"""README charts and CSV exports, built from the survey marts."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.paths import EXPORTS, PROCESSED
from src.viz import CORAL, LIGHT, NAVY, add_source, apply_style, save_fig, seq_colors

RESOLUTION_ORDER = ["Yes", "Partly", "Still in progress", "No"]
SHORT_LABELS = {"Applied or industrial (food, environmental, chemical)": "Applied or industrial"}


def _read(name: str) -> pd.DataFrame:
    path = PROCESSED / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def _finish(fig: plt.Figure, name: str) -> Path:
    add_source(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return save_fig(fig, name)


def chart_nps_distribution() -> Path | None:
    survey = _read("fact_survey_response.csv")
    kpis = _read("mart_cx_kpis.csv")
    if survey.empty or kpis.empty:
        return None
    valid = survey[~survey["exclude_from_metrics"].astype(bool)]
    counts = valid["nps"].value_counts().reindex(range(0, 11), fill_value=0)
    shares = counts / counts.sum() * 100
    k = kpis.iloc[0]

    apply_style()
    fig, ax = plt.subplots(figsize=(7.5, 4))
    colors = [CORAL if v <= 6 else LIGHT if v <= 8 else NAVY for v in shares.index]
    shares.plot.bar(ax=ax, color=colors, width=0.75, rot=0)
    ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=2, fontsize=8.5)
    ax.set_ylim(0, shares.max() * 1.18)
    ax.set_title(
        f"Likelihood to recommend: NPS {k['nps']:+.0f} "
        f"({k['promoter_share']:.0%} promoters, {k['detractor_share']:.0%} detractors)"
    )
    ax.set_xlabel("Score (0 = not at all likely, 10 = extremely likely)")
    ax.set_ylabel(f"% of valid responses (n={int(k['n']):,})")
    ax.grid(axis="x", visible=False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (CORAL, LIGHT, NAVY)]
    ax.legend(handles, ["Detractors (0-6)", "Passives (7-8)", "Promoters (9-10)"], frameon=False, loc="upper left")
    return _finish(fig, "nps_distribution.png")


def chart_nps_by_org() -> Path | None:
    kpis = _read("mart_cx_kpis.csv")
    seg = _read("mart_survey_by_segment.csv")
    if kpis.empty or seg.empty:
        return None
    df = seg[seg["dimension"] == "org_type"].sort_values("nps")
    labels = [f"{SHORT_LABELS.get(lvl, lvl)} (n={n})" for lvl, n in zip(df["level"], df["n"])]
    s = pd.Series(df["nps"].values, index=labels)
    s[f"All respondents (n={int(kpis.loc[0, 'n']):,})"] = kpis.loc[0, "nps"]

    apply_style()
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = [CORAL if v < 0 else NAVY for v in s]
    s.plot.barh(ax=ax, color=colors, width=0.65)
    ax.bar_label(ax.containers[0], fmt="%+.0f", padding=3)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.axvline(0, color="#9a9a9a", linewidth=0.8)
    lo, hi = min(s.min(), 0), max(s.max(), 0)
    pad = (hi - lo) * 0.15 or 10
    ax.set_xlim(lo - (pad if lo < 0 else 0), hi + pad)
    ax.set_title("Net Promoter Score by organization type")
    ax.set_xlabel("NPS (% promoters minus % detractors)")
    ax.grid(axis="y", visible=False)
    return _finish(fig, "nps_by_org.png")


def chart_area_satisfaction() -> Path | None:
    df = _read("mart_area_satisfaction.csv")
    if df.empty:
        return None
    df = df.sort_values("satisfied_pct").set_index("area")
    plot_df = (
        df[["dissatisfied_pct", "neutral_pct", "satisfied_pct"]]
        .rename(columns={"dissatisfied_pct": "Dissatisfied (1-2)", "neutral_pct": "Neutral (3)", "satisfied_pct": "Satisfied (4-5)"})
        * 100
    )

    apply_style()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    plot_df.plot.barh(ax=ax, stacked=True, color=[CORAL, LIGHT, NAVY], width=0.7)
    for container, color in zip(ax.containers, ["white", "#333333", "white"]):
        ax.bar_label(container, fmt="%.0f%%", label_type="center", fontsize=8.5, color=color)
    ax.set_title("Satisfaction with each part of the service")
    ax.set_xlabel("% of respondents who rated the area")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.4, -0.3))
    return _finish(fig, "area_satisfaction.png")


def chart_key_drivers() -> Path | None:
    df = _read("model_key_drivers.csv")
    if df.empty:
        return None
    df = df.dropna(subset=["importance_r"]).sort_values("importance_r")
    s = df.set_index("area")["importance_r"]

    apply_style()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    s.plot.barh(ax=ax, color=seq_colors(s), width=0.7)
    labels = [f"r = {r:.2f}   ({sat:.0%} satisfied)" for r, sat in zip(df["importance_r"], df["satisfied_pct"])]
    ax.bar_label(ax.containers[0], labels=labels, padding=3, fontsize=8.5)
    ax.set_xlim(0, s.max() * 1.45)
    ax.set_title("Key drivers of likelihood to recommend")
    ax.set_xlabel(f"Correlation between area satisfaction and 0-10 recommend score (n={int(df['n'].max()):,})")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    return _finish(fig, "key_drivers.png")


def chart_nps_by_resolution() -> Path | None:
    df = _read("mart_nps_by_resolution.csv")
    if df.empty:
        return None
    df["resolved_label"] = pd.Categorical(df["resolved_label"], categories=RESOLUTION_ORDER, ordered=True)
    df = df.sort_values("resolved_label")
    s = pd.Series(df["nps"].values, index=[f"{l}\n(n={n})" for l, n in zip(df["resolved_label"], df["n"])])

    apply_style()
    fig, ax = plt.subplots(figsize=(6.5, 4))
    s.plot.bar(ax=ax, color=[CORAL if v < 0 else NAVY for v in s], width=0.6, rot=0)
    ax.bar_label(ax.containers[0], fmt="%+.0f", padding=3)
    ax.axhline(0, color="#9a9a9a", linewidth=0.8)
    lo, hi = min(s.min(), 0), max(s.max(), 0)
    pad = (hi - lo) * 0.15 or 10
    ax.set_ylim(lo - (pad if lo < 0 else 0), hi + pad)
    ax.set_title("NPS by whether the last issue was resolved")
    ax.set_xlabel("Was your issue or request resolved?")
    ax.set_ylabel("NPS")
    ax.grid(axis="x", visible=False)
    return _finish(fig, "nps_by_resolution.png")


def chart_website_blockers() -> Path | None:
    df = _read("mart_web_blockers.csv")
    if df.empty:
        return None
    s = (df.set_index("blocker")["share_of_answering"] * 100).sort_values()

    apply_style()
    fig, ax = plt.subplots(figsize=(7, 3.8))
    s.plot.barh(ax=ax, color=NAVY, width=0.65)
    ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3)
    ax.set_xlim(0, s.max() * 1.15)
    ax.set_title("What got in the way on the website")
    ax.set_xlabel("% of respondents who reported a problem (multiple answers allowed)")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    return _finish(fig, "website_blockers.png")


def chart_comment_themes() -> Path | None:
    df = _read("mart_comment_themes.csv")
    if df.empty:
        return None
    df["group"] = df["source_type"].map({"improve": "improve", "nine_ten": "improve", "value": "value"})
    tab = df.pivot_table(index="theme", columns="group", values="n", aggfunc="sum", fill_value=0)
    tab = tab.drop(index="Other", errors="ignore")
    shares = tab / tab.sum() * 100
    shares = shares.sort_values("improve") if "improve" in shares else shares

    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True)
    panels = [
        ("improve", "What to improve (Q20, Q21)", CORAL),
        ("value", "What customers value (Q22)", NAVY),
    ]
    for ax, (col, title, color) in zip(axes, panels):
        if col not in shares or tab[col].sum() == 0:
            ax.set_axis_off()
            continue
        shares[col].plot.barh(ax=ax, color=color, width=0.7)
        ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3, fontsize=8.5)
        ax.set_xlim(0, shares[col].max() * 1.25)
        ax.set_title(f"{title}, n={int(tab[col].sum())}", fontsize=10.5)
        ax.set_xlabel("% of coded comments")
        ax.set_ylabel("")
        ax.grid(axis="y", visible=False)
    fig.suptitle("Open-text comments by theme", x=0.01, ha="left", fontsize=12)
    return _finish(fig, "comment_themes.png")


def export_tables() -> None:
    EXPORTS.mkdir(parents=True, exist_ok=True)
    for name in [
        "mart_cx_kpis.csv",
        "mart_area_satisfaction.csv",
        "mart_nps_by_resolution.csv",
        "mart_survey_by_segment.csv",
        "mart_web_blockers.csv",
        "mart_comment_themes.csv",
        "model_key_drivers.csv",
        "eval_summary.csv",
    ]:
        src = PROCESSED / name
        if src.exists():
            (EXPORTS / name).write_bytes(src.read_bytes())


def run_insights() -> None:
    paths = [
        chart_nps_distribution(),
        chart_nps_by_org(),
        chart_area_satisfaction(),
        chart_key_drivers(),
        chart_nps_by_resolution(),
        chart_website_blockers(),
        chart_comment_themes(),
    ]
    export_tables()
    for p in paths:
        if p:
            print(f"   figure {p}")
    print(f"   exports -> {EXPORTS}")
