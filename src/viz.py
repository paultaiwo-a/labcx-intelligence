"""Shared matplotlib settings for the README figures."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from src.paths import FIGURES

# Palette: navy base, coral for the number that needs attention,
# light grey for "missing" or background parts, Blues for ordered values.
NAVY = "#1F4E79"
CORAL = "#E07A5F"
LIGHT = "#D9DEE4"
TEXT = "#333333"
SEQ_CMAP = "Blues"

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
            "grid.color": "#ebebeb",
            "text.color": TEXT,
            "axes.labelcolor": TEXT,
            "axes.titlecolor": TEXT,
            "axes.edgecolor": "#9a9a9a",
            "xtick.color": TEXT,
            "ytick.color": TEXT,
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
        }
    )


def seq_colors(values, lo: float = 0.45, hi: float = 0.9) -> list:
    """Shades from SEQ_CMAP: larger values get darker colours."""
    values = list(values)
    vmin, vmax = min(values), max(values)
    cmap = plt.get_cmap(SEQ_CMAP)
    if vmax == vmin:
        return [cmap(hi)] * len(values)
    return [cmap(lo + (v - vmin) / (vmax - vmin) * (hi - lo)) for v in values]


def add_source(fig: plt.Figure) -> None:
    fig.text(0.01, 0.01, SOURCE_NOTE, fontsize=7, color="grey")


def save_fig(fig: plt.Figure, name: str) -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / name
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out
