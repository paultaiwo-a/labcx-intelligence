"""Chart style: color-blind safe, dense, editorial."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.transforms import offset_copy

from src.paths import FIGURES

INK = "#1c2430"
MUTED = "#6b7280"
GRID = "#e8ecf0"
ACCENT = "#1170aa"
HIGHLIGHT = "#fc7d0b"
NEUTRAL = "#c8ced6"
GOOD = "#2a9d5c"
TILE_BG = "#f4f6f8"

SOURCE_NOTE = "Source: Vireo Lab Supply demo. Qualtrics survey export + simulated support tickets and CRM."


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
            "axes.titleweight": "bold",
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
    """Title states the finding; subtitle says what the numbers mean in plain words."""
    fig.text(0.01, 0.98, title, fontsize=15, fontweight="bold", color=INK, va="top")
    if subtitle:
        below_title = offset_copy(fig.transFigure, fig=fig, y=-24, units="points")
        fig.text(0.01, 0.98, subtitle, fontsize=10.5, color=MUTED, va="top", linespacing=1.4, transform=below_title)


def save_fig(fig: plt.Figure, name: str) -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / name
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out
