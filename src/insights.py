"""Story-first charts and CSV exports for the README results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.paths import EXPORTS, PROCESSED
from src.viz import CORAL, LIGHT, NAVY, add_source, apply_style, save_fig, seq_colors

MIN_N = 30  # response-time bands with fewer rated tickets than this are dropped
BAND_ORDER = ["<1h", "1-4h", "4-24h", "24h+"]


def _read(name: str) -> pd.DataFrame:
    path = PROCESSED / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def chart_survey_vs_tickets() -> Path | None:
    kpis = _read("mart_cx_kpis.csv")
    tickets = _read("fact_ticket.csv")
    if kpis.empty:
        return None
    kpis = kpis.set_index("source")
    n_rated = int(tickets["csat"].notna().sum()) if not tickets.empty else None
    labels = {
        "survey": f"Survey\n(n={int(kpis.loc['survey', 'n'])})",
        "tickets": f"Support tickets\n(n={n_rated:,} rated)" if n_rated else "Support tickets",
    }
    s = kpis["low_csat_rate"].rename(index=labels) * 100

    apply_style()
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    colors = [CORAL if label.startswith("Survey") else NAVY for label in s.index]
    s.plot.bar(ax=ax, color=colors, width=0.55, rot=0)
    ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3)
    ax.set_title("Low CSAT (1 or 2 out of 5): survey vs tickets")
    ax.set_ylabel("% of responses")
    ax.set_xlabel("")
    ax.set_ylim(0, s.max() * 1.2)
    ax.grid(axis="x", visible=False)
    add_source(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return save_fig(fig, "survey_vs_tickets.png")


def chart_low_csat_by_response_time() -> Path | None:
    rates = _read("model_driver_rates.csv")
    if rates.empty:
        return None
    df = rates[(rates["dimension"] == "response_time_band") & (rates["n"] >= MIN_N)].copy()
    if df.empty:
        return None
    df["level"] = pd.Categorical(df["level"], categories=BAND_ORDER, ordered=True)
    df = df.sort_values("level")
    df["label"] = [f"{lvl}\n(n={int(n):,})" for lvl, n in zip(df["level"], df["n"])]
    s = df.set_index("label")["low_csat_rate"] * 100

    apply_style()
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    s.plot.bar(ax=ax, color=seq_colors(range(len(s))), width=0.55, rot=0)
    ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
    ax.set_title("Low CSAT rate by first response time")
    ax.set_ylabel("% of rated tickets with CSAT 1-2")
    ax.set_xlabel("First response time")
    ax.set_ylim(0, s.max() * 1.2)
    ax.grid(axis="x", visible=False)
    add_source(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return save_fig(fig, "low_csat_by_response_time.png")


def chart_rating_coverage() -> Path | None:
    bias = _read("bias_ticket_rating_rates.csv")
    if bias.empty:
        return None
    df = bias[bias["dimension"] == "channel"].set_index("level")
    df.index = df.index.str.capitalize()
    all_rate = (df["rating_rate"] * df["n"]).sum() / df["n"].sum()
    df.loc["All tickets", "rating_rate"] = all_rate
    df = df.sort_values("rating_rate")
    df = pd.concat([df.drop("All tickets"), df.loc[["All tickets"]]])

    plot_df = pd.DataFrame(
        {"Rated": df["rating_rate"] * 100, "Not rated": (1 - df["rating_rate"]) * 100}
    )

    apply_style()
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    plot_df.plot.barh(ax=ax, stacked=True, color=[NAVY, LIGHT], width=0.65)
    for container, text_color in zip(ax.containers, ["white", "#333333"]):
        ax.bar_label(container, fmt="%.0f%%", label_type="center", fontsize=9, color=text_color)
    ax.set_title("Share of support tickets with a CSAT rating, by channel")
    ax.set_xlabel("% of tickets")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.32))
    add_source(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return save_fig(fig, "rating_coverage_by_channel.png")


def chart_theme_volume() -> Path | None:
    themes = _read("mart_ai_audit.csv")
    if themes.empty:
        codes = _read("text_codes.csv")
        if codes.empty:
            return None
        df = codes["theme"].value_counts().rename_axis("theme").reset_index(name="n")
    else:
        df = themes.copy()
        if "coder" in df.columns:
            df = df[df["coder"] == "llm_v1"]
    n_other = int(df.loc[df["theme"] == "Other", "n"].sum())
    s = df[df["theme"] != "Other"].set_index("theme")["n"].sort_values()
    if s.empty:
        return None

    apply_style()
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    s.plot.barh(ax=ax, color=seq_colors(s), width=0.7)
    ax.bar_label(ax.containers[0], padding=3)
    ax.set_title("Open-text themes, coded")
    ax.set_xlabel(f"Number of mentions (n={s.sum()}; {n_other} coded as Other not shown)")
    ax.set_ylabel("")
    ax.set_xlim(0, s.max() * 1.12)
    ax.grid(axis="y", visible=False)
    add_source(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return save_fig(fig, "theme_volume.png")


def export_tables() -> None:
    EXPORTS.mkdir(parents=True, exist_ok=True)
    for name in [
        "mart_cx_kpis.csv",
        "mart_ticket_drivers.csv",
        "mart_low_csat_risk.csv",
        "eval_summary.csv",
        "model_driver_odds_ratios.csv",
    ]:
        src = PROCESSED / name
        if src.exists():
            dst = EXPORTS / name
            dst.write_bytes(src.read_bytes())


def run_insights() -> None:
    paths = [
        chart_survey_vs_tickets(),
        chart_low_csat_by_response_time(),
        chart_rating_coverage(),
        chart_theme_volume(),
    ]
    export_tables()
    for p in paths:
        if p:
            print(f"   figure {p}")
    print(f"   exports -> {EXPORTS}")
