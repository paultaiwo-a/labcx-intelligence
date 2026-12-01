"""README charts (pandas + matplotlib)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.paths import FIGURES

NAVY = "#1F4E79"  # main colour
CORAL = "#E07A5F"  # the side that needs attention
LIGHT = "#D9DEE4"  # neutral / background
SOURCE = "Source: Vireo Lab Supply customer survey (Qualtrics), valid responses only"

plt.rcParams.update(
    {
        "figure.dpi": 120,
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#ebebeb",
        "axes.axisbelow": True,
        "text.color": "#333333",
        "axes.labelcolor": "#333333",
        "axes.titlecolor": "#333333",
        "axes.edgecolor": "#9a9a9a",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
    }
)


def save(fig: plt.Figure, name: str) -> None:
    fig.text(0.01, 0.01, SOURCE, fontsize=7, color="grey")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIGURES / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def nps_distribution(valid: pd.DataFrame, kpis: pd.Series) -> None:
    shares = valid["nps"].value_counts(normalize=True).reindex(range(11), fill_value=0) * 100
    colors = [CORAL if s <= 6 else LIGHT if s <= 8 else NAVY for s in shares.index]

    fig, ax = plt.subplots(figsize=(7.5, 4))
    shares.plot.bar(ax=ax, color=colors, width=0.75, rot=0)
    ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=2, fontsize=8.5)
    ax.set_ylim(0, shares.max() * 1.18)
    ax.set_title(
        f"Likelihood to recommend: NPS {kpis['nps']:+.0f} "
        f"({kpis['promoters']:.0%} promoters, {kpis['detractors']:.0%} detractors)"
    )
    ax.set_xlabel("Score (0 = not at all likely, 10 = extremely likely)")
    ax.set_ylabel(f"% of responses (n={int(kpis['responses']):,})")
    ax.grid(axis="x", visible=False)
    legend = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (CORAL, LIGHT, NAVY)]
    ax.legend(legend, ["Detractors (0-6)", "Passives (7-8)", "Promoters (9-10)"], frameon=False, loc="upper left")
    save(fig, "nps_distribution.png")


def area_satisfaction(table: pd.DataFrame) -> None:
    df = table.sort_values("satisfied")[["dissatisfied", "neutral", "satisfied"]] * 100
    df.columns = ["Dissatisfied (1-2)", "Neutral (3)", "Satisfied (4-5)"]

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    df.plot.barh(ax=ax, stacked=True, color=[CORAL, LIGHT, NAVY], width=0.7)
    for bars, color in zip(ax.containers, ["white", "#333333", "white"]):
        ax.bar_label(bars, fmt="%.0f%%", label_type="center", fontsize=8.5, color=color)
    ax.set_title("Satisfaction with each part of the service")
    ax.set_xlabel("% of respondents who rated the area")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.4, -0.3))
    save(fig, "area_satisfaction.png")


def key_drivers(table: pd.DataFrame, n: int) -> None:
    df = table.sort_values("correlation_with_nps")
    r = df["correlation_with_nps"]
    shades = plt.get_cmap("Blues")([0.45 + 0.45 * (v - r.min()) / (r.max() - r.min()) for v in r])

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    r.plot.barh(ax=ax, color=shades, width=0.7)
    labels = [f"r = {v:.2f}   ({s:.0%} satisfied)" for v, s in zip(r, df["satisfied"])]
    ax.bar_label(ax.containers[0], labels=labels, padding=3, fontsize=8.5)
    ax.set_xlim(0, r.max() * 1.45)
    ax.set_title("Key drivers of likelihood to recommend")
    ax.set_xlabel(f"Correlation between area satisfaction and 0-10 recommend score (n={n:,})")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    save(fig, "key_drivers.png")


def comment_themes(table: pd.DataFrame, counts: pd.Series) -> None:
    df = table.drop(index="Other", errors="ignore").sort_values("improve") * 100

    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True)
    panels = [("improve", "What to improve (Q20, Q21)", CORAL), ("value", "What customers value (Q22)", NAVY)]
    for ax, (col, title, color) in zip(axes, panels):
        df[col].plot.barh(ax=ax, color=color, width=0.7)
        ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3, fontsize=8.5)
        ax.set_xlim(0, df[col].max() * 1.25)
        ax.set_title(f"{title}, n={counts[col]}", fontsize=10.5)
        ax.set_xlabel("% of comments")
        ax.set_ylabel("")
        ax.grid(axis="y", visible=False)
    fig.suptitle("Open-text comments by theme", x=0.01, ha="left", fontsize=12)
    save(fig, "comment_themes.png")
