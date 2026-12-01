"""Story-first charts and CSV exports for the README results."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.paths import EXPORTS, PROCESSED
from src.viz import (
    ACCENT,
    GOOD,
    HIGHLIGHT,
    INK,
    MUTED,
    NEUTRAL,
    TILE_BG,
    SOURCE_NOTE,
    add_header,
    apply_style,
    polish_axes,
    save_fig,
)


def _read(name: str) -> pd.DataFrame:
    path = PROCESSED / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


MIN_N = 30  # bands smaller than this are too noisy to show as a bar

BAND_LABELS = {
    "<1h": "Under 1 hour",
    "1-4h": "1 to 4 hours",
    "4-24h": "4 to 24 hours",
    "24h+": "Over 24 hours",
}


def _two_prop_p(p1: float, n1: float, p2: float, n2: float) -> float:
    """Two-sided p-value for a difference in two proportions (normal approximation)."""
    pooled = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = abs(p1 - p2) / se
    return math.erfc(z / math.sqrt(2))


def _pct(v: float, digits: int = 0) -> str:
    return f"{v:.{digits}%}"


def chart_at_a_glance() -> Path | None:
    """One image with the four headline numbers, each with a one-line meaning."""
    kpis = _read("mart_cx_kpis.csv")
    evals = _read("eval_summary.csv")
    if kpis.empty:
        return None
    tickets = kpis[kpis["source"] == "tickets"].iloc[0]
    survey = kpis[kpis["source"] == "survey"].iloc[0]

    tiles = [
        (
            f"{survey['nps']:+.0f}",
            "Net Promoter Score",
            "More customers would warn others\naway than recommend us.",
            HIGHLIGHT,
        ),
        (
            _pct(survey["low_csat_rate"]),
            "of survey answers are unhappy",
            f"Rated 1 or 2 out of 5. On support\ntickets it is only {_pct(tickets['low_csat_rate'])}.",
            HIGHLIGHT,
        ),
        (
            _pct(1 - tickets["rating_rate"]),
            "of tickets are never rated",
            "Ticket satisfaction scores only\nhear from about half of customers.",
            HIGHLIGHT,
        ),
    ]
    if not evals.empty:
        kappa = float(evals["theme_kappa"].iloc[0])
        bar = float(evals["kappa_bar"].iloc[0])
        ok = kappa >= bar
        tiles.append(
            (
                f"{kappa:.2f}",
                "AI vs human topic agreement",
                f"{'Passes' if ok else 'Below'} the {bar:.2f} bar (1.00 = perfect).\n"
                f"{'The AI topic tags can be trusted.' if ok else 'Treat AI topic tags with care.'}",
                GOOD if ok else HIGHLIGHT,
            )
        )

    apply_style()
    fig, axes = plt.subplots(1, len(tiles), figsize=(3.4 * len(tiles), 3.1))
    for ax, (value, label, meaning, color) in zip(axes, tiles):
        ax.set_axis_off()
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color=TILE_BG, zorder=0))
        ax.add_patch(plt.Rectangle((0, 0.96), 1, 0.04, transform=ax.transAxes, color=color, zorder=1))
        ax.text(0.07, 0.78, value, fontsize=32, fontweight="bold", color=color, va="center", transform=ax.transAxes)
        ax.text(0.07, 0.55, label, fontsize=11, fontweight="bold", color=INK, va="center", transform=ax.transAxes)
        ax.text(0.07, 0.30, meaning, fontsize=9.5, color=MUTED, va="center", transform=ax.transAxes, linespacing=1.4)
    add_header(fig, "LabCX at a glance", "Orange = needs attention. Green = healthy.")
    fig.text(0.01, -0.03, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.82), w_pad=1.5)
    return save_fig(fig, "at_a_glance.png")


def chart_low_csat_by_response_time() -> Path | None:
    rates = _read("model_driver_rates.csv")
    if rates.empty:
        return None
    df = rates[rates["dimension"] == "response_time_band"].copy()
    dropped = df[(df["n"] > 0) & (df["n"] < MIN_N)]
    df = df[df["n"] >= MIN_N]
    if df.empty:
        return None

    order = list(BAND_LABELS)
    df["level"] = pd.Categorical(df["level"], categories=order, ordered=True)
    df = df.sort_values("level")
    fast = df.iloc[0]
    slowest = df.iloc[-1]

    apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    labels = [f"{BAND_LABELS[str(l)]}\n{int(n):,} tickets" for l, n in zip(df["level"], df["n"])]
    colors = [ACCENT] + [HIGHLIGHT] * (len(df) - 1)
    bars = ax.bar(labels, df["low_csat_rate"], color=colors, width=0.55)
    for bar, y in zip(bars, df["low_csat_rate"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2, y, f" {y:.1%}",
            ha="center", va="bottom", fontsize=16, fontweight="bold", color=INK,
        )
    ax.set_ylim(0, df["low_csat_rate"].max() * 1.3)
    ax.set_yticks([])
    ax.spines["bottom"].set_visible(True)
    ax.tick_params(axis="x", colors=INK, labelsize=11, length=0)
    polish_axes(ax, grid="none")

    note = "Share of rated tickets scored 1 or 2 out of 5 (unhappy). Higher is worse."
    if len(df) > 1 and fast["low_csat_rate"] > 0:
        lift = slowest["low_csat_rate"] / fast["low_csat_rate"] - 1
        p = _two_prop_p(fast["low_csat_rate"], fast["n"], slowest["low_csat_rate"], slowest["n"])
        if p < 0.05:
            title = f"Slower first replies: {lift:.0%} more unhappy customers"
        else:
            title = "Slower first replies: slightly more unhappy customers"
            note += "\nThe gap is small and could still be chance (p = %.2f). Worth watching, not yet proven." % p
    else:
        title = "Unhappy customers by first reply time"
    if not dropped.empty:
        note += "\nNot shown: " + ", ".join(
            f"{BAND_LABELS[l].lower()} ({int(n)} tickets, too few to compare)"
            for l, n in zip(dropped["level"], dropped["n"])
        ) + "."
    add_header(fig, title, note)
    fig.text(0.01, -0.02, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.78))
    return save_fig(fig, "low_csat_by_response_time.png")


def chart_rating_coverage() -> Path | None:
    bias = _read("bias_ticket_rating_rates.csv")
    if bias.empty:
        return None
    df = bias[bias["dimension"] == "channel"].copy()
    total_n = df["n"].sum()
    overall = (df["rating_rate"] * df["n"]).sum() / total_n
    df = df.sort_values("rating_rate", ascending=False)
    names = ["All tickets"] + [c.capitalize() for c in df["level"]]
    rated = [overall] + list(df["rating_rate"])

    apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    y = list(range(len(names)))[::-1]
    unrated = [1 - r for r in rated]
    ax.barh(y, rated, color=ACCENT, height=0.62, label="Rated")
    ax.barh(y, unrated, left=rated, color=NEUTRAL, height=0.62, label="Never rated")
    for yi, r, name in zip(y, rated, names):
        weight = "bold" if name == "All tickets" else "normal"
        ax.text(r / 2, yi, _pct(r), ha="center", va="center", color="white", fontsize=11, fontweight="bold")
        ax.text(r + (1 - r) / 2, yi, _pct(1 - r), ha="center", va="center", color=INK, fontsize=11, fontweight=weight)
    ax.set_yticks(y, names)
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.set_xlim(0, 1)
    ax.set_xticks([])
    polish_axes(ax, grid="none")
    ax.spines["bottom"].set_visible(False)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, fontsize=10)
    add_header(
        fig,
        f"{_pct(1 - overall)} of support tickets never get a rating",
        f"Out of {int(total_n):,} tickets. Satisfaction scores only reflect customers who answered,\n"
        "so they may not represent everyone. Every channel has the same gap.",
    )
    fig.text(0.01, -0.06, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.82))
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
    df = df[df["theme"] != "Other"].sort_values("n")
    if df.empty:
        return None
    total = df["n"].sum()
    top_n = df["n"].max()
    top = df[df["n"] == top_n]["theme"].tolist()

    apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    colors = [HIGHLIGHT if t in top else NEUTRAL for t in df["theme"]]
    ax.barh(df["theme"], df["n"], color=colors, height=0.7)
    for t, n in zip(df["theme"], df["n"]):
        ax.text(n, t, f"  {int(n)}  ({n / total:.0%})", va="center", fontsize=10.5,
                color=INK, fontweight="bold" if t in top else "normal")
    ax.set_xlim(0, top_n * 1.3)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=11)
    polish_axes(ax, grid="none")
    ax.spines["bottom"].set_visible(False)
    spread = (top_n - df["n"].min()) / total
    if spread < 0.08:
        title = "No single topic dominates: mentions are spread evenly"
    else:
        title = f"Customers mention {' and '.join(t.lower() for t in top)} most"
    sub = f"Each bar: mentions (share) across {int(total)} comments and ticket subjects."
    if n_other:
        sub += f"\n{n_other} more were too vague to place in a topic and are left out."
    add_header(fig, title, sub)
    fig.text(0.01, -0.02, SOURCE_NOTE, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.82))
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
        chart_at_a_glance(),
        chart_low_csat_by_response_time(),
        chart_rating_coverage(),
        chart_theme_volume(),
    ]
    export_tables()
    for p in paths:
        if p:
            print(f"   figure {p}")
    print(f"   exports -> {EXPORTS}")
