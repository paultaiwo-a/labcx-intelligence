"""Story-first charts and CSV exports for the README results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.paths import EXPORTS, PROCESSED
from src.viz import (
    ACCENT,
    HIGHLIGHT,
    MUTED,
    NEUTRAL,
    SOURCE_NOTE,
    add_header,
    apply_style,
    polish_axes,
    save_fig,
)


def _read(name: str) -> pd.DataFrame:
    path = PROCESSED / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def chart_low_csat_by_response_time() -> Path | None:
    rates = _read("model_driver_rates.csv")
    if rates.empty:
        return None
    df = rates[rates["dimension"] == "response_time_band"].copy()
    df = df[df["n"] > 0].sort_values("n", ascending=False)
    if df.empty:
        return None

    apply_style()
    order = ["<1h", "1-4h", "4-24h", "24h+"]
    df["level"] = pd.Categorical(df["level"], categories=order, ordered=True)
    df = df.sort_values("level")

    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    colors = [HIGHLIGHT if x in {"1-4h", "4-24h", "24h+"} else ACCENT for x in df["level"]]
    ax.bar(df["level"].astype(str), df["low_csat_rate"], color=colors, width=0.7)
    ax.set_ylabel("Low CSAT rate")
    ax.set_xlabel("First response time")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    for x, y, n in zip(df["level"].astype(str), df["low_csat_rate"], df["n"]):
        if pd.notna(y):
            ax.text(x, y + 0.004, f"n={int(n)}", ha="center", va="bottom", fontsize=9, color=MUTED)
    polish_axes(ax, grid="y")
    add_header(
        fig,
        "Longer first response, higher low-CSAT rate",
        "Rated tickets only. Highlighted bars are slower bands.",
    )
    fig.text(0.01, -0.02, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    return save_fig(fig, "low_csat_by_response_time.png")


def chart_rating_coverage() -> Path | None:
    bias = _read("bias_ticket_rating_rates.csv")
    if bias.empty:
        return None
    df = bias[bias["dimension"] == "channel"].sort_values("rating_rate")
    apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.barh(df["level"], df["rating_rate"], color=ACCENT, height=0.65)
    ax.axvline(df["rating_rate"].mean(), color=HIGHLIGHT, linewidth=1.4, linestyle="--", label="mean")
    ax.set_xlabel("Rating rate")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    polish_axes(ax, grid="x")
    ax.legend(frameon=False, loc="lower right")
    add_header(
        fig,
        "CSAT coverage varies by channel",
        "Unrated tickets are missing from satisfaction denominators — not silent 5s.",
    )
    fig.text(0.01, -0.02, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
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
    df = df[df["theme"] != "Other"].sort_values("n")
    if df.empty:
        return None

    apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.barh(df["theme"], df["n"], color=[ACCENT if t != "Response time" else HIGHLIGHT for t in df["theme"]])
    ax.set_xlabel("Coded comments / subjects")
    polish_axes(ax, grid="x")
    add_header(
        fig,
        "Open-text themes after codebook coding",
        "LLM coder (offline-reproducible). Other excluded from the ranking view.",
    )
    fig.text(0.01, -0.02, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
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
        chart_low_csat_by_response_time(),
        chart_rating_coverage(),
        chart_theme_volume(),
    ]
    export_tables()
    for p in paths:
        if p:
            print(f"   figure {p}")
    print(f"   exports -> {EXPORTS}")
