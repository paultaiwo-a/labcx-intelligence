"""Shared matplotlib settings for the README figures."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from src.paths import FIGURES

BLUE = "tab:blue"
GREY = "lightgrey"

SOURCE_NOTE = "Source: Qualtrics survey export, simulated support tickets and CRM (Vireo Lab Supply demo)"


def apply_style() -> None:
    plt.style.use("default")
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": "#e5e5e5",
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
        }
    )


def add_source(fig: plt.Figure) -> None:
    fig.text(0.01, 0.01, SOURCE_NOTE, fontsize=7, color="grey")


def save_fig(fig: plt.Figure, name: str) -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / name
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out
