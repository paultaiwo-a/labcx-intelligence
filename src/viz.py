"""Chart style: color-blind safe, dense, editorial."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from src.paths import FIGURES

INK = "#1c2430"
MUTED = "#6b7280"
GRID = "#e8ecf0"
ACCENT = "#1170aa"
HIGHLIGHT = "#fc7d0b"
NEUTRAL = "#a3acb9"

SOURCE_NOTE = "Source: Vireo Lab Supply demo — Qualtrics export + simulated tickets/CRM"


def apply_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": GRID,
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": INK,
            "text.color": INK,
            "axes.grid": False,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": True,
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "semibold",
            "axes.labelsize": 11,
            "figure.dpi": 120,
        }
    )


def polish_axes(ax: plt.Axes, *, grid: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", colors=MUTED, length=3)
    if grid == "y":
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    elif grid == "x":
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)


def add_header(fig: plt.Figure, title: str, subtitle: str | None = None) -> None:
    fig.text(0.01, 0.98, title, fontsize=14, fontweight="semibold", color=INK, va="top")
    if subtitle:
        fig.text(0.01, 0.935, subtitle, fontsize=10, color=MUTED, va="top")


def save_fig(fig: plt.Figure, name: str) -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / name
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out
