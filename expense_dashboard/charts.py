"""
charts.py - Visualization Functions
Responsibilities: Generate matplotlib figures for bar, pie, and line charts
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
from matplotlib.figure import Figure


# ──────────────────────────────────────────────
# Shared Style Configuration
# ──────────────────────────────────────────────
# Premium dark-mode color palette
PALETTE = [
    "#7C3AED",  # violet
    "#06B6D4",  # cyan
    "#F59E0B",  # amber
    "#10B981",  # emerald
    "#EF4444",  # red
    "#3B82F6",  # blue
    "#EC4899",  # pink
    "#84CC16",  # lime
    "#F97316",  # orange
    "#A855F7",  # purple
]

BG_COLOR = "#0F172A"       # dark navy background
GRID_COLOR = "#1E293B"     # subtle grid lines
TEXT_COLOR = "#E2E8F0"     # light text
ACCENT_COLOR = "#7C3AED"   # primary accent


def _apply_dark_style(ax, fig) -> None:
    """Apply consistent dark-mode styling to a matplotlib figure."""
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.tick_params(colors=TEXT_COLOR, labelsize=10)
    ax.xaxis.label.set_color(TEXT_COLOR)
    ax.yaxis.label.set_color(TEXT_COLOR)
    ax.title.set_color(TEXT_COLOR)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID_COLOR)
    ax.grid(color=GRID_COLOR, linestyle="--", linewidth=0.6, alpha=0.7)


# ──────────────────────────────────────────────
# Bar Chart — Category-wise Spending
# ──────────────────────────────────────────────
def plot_bar_chart(data: pd.Series) -> Figure:
    """
    Generate a horizontal bar chart for category-wise expenses.

    Args:
        data (pd.Series): Indexed by category, values are total amounts.

    Returns:
        Figure: Matplotlib figure ready for Streamlit rendering.
    """
    fig, ax = plt.subplots(figsize=(9, max(4, len(data) * 0.6)))
    _apply_dark_style(ax, fig)

    if data.empty:
        ax.text(
            0.5, 0.5, "No data available",
            ha="center", va="center", color=TEXT_COLOR, fontsize=13
        )
        return fig

    colors = [PALETTE[i % len(PALETTE)] for i in range(len(data))]
    bars = ax.barh(data.index, data.values, color=colors, height=0.55, edgecolor="none")

    # Value labels on bars
    for bar, val in zip(bars, data.values):
        ax.text(
            bar.get_width() + max(data.values) * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"₹{val:,.2f}",
            va="center", ha="left", color=TEXT_COLOR, fontsize=9, fontweight="bold"
        )

    ax.set_xlabel("Amount (₹)", fontsize=11)
    ax.set_title("💸 Spending by Category", fontsize=14, fontweight="bold", pad=15)
    ax.invert_yaxis()
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


# ──────────────────────────────────────────────
# Pie Chart — Category Distribution
# ──────────────────────────────────────────────
def plot_pie_chart(data: pd.Series) -> Figure:
    """
    Generate a donut-style pie chart for spending distribution.

    Args:
        data (pd.Series): Indexed by category, values are total amounts.

    Returns:
        Figure: Matplotlib figure ready for Streamlit rendering.
    """
    fig, ax = plt.subplots(figsize=(7, 7))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    if data.empty:
        ax.text(
            0.5, 0.5, "No data available",
            ha="center", va="center", color=TEXT_COLOR, fontsize=13
        )
        return fig

    colors = [PALETTE[i % len(PALETTE)] for i in range(len(data))]

    wedges, texts, autotexts = ax.pie(
        data.values,
        labels=None,
        colors=colors,
        autopct="%1.1f%%",
        startangle=140,
        pctdistance=0.78,
        wedgeprops=dict(width=0.55, edgecolor=BG_COLOR, linewidth=2),
    )

    for at in autotexts:
        at.set_color(TEXT_COLOR)
        at.set_fontsize(9)
        at.set_fontweight("bold")

    # Legend
    legend_patches = [
        mpatches.Patch(color=colors[i], label=f"{cat}  ₹{val:,.0f}")
        for i, (cat, val) in enumerate(data.items())
    ]
    ax.legend(
        handles=legend_patches,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=2,
        fontsize=9,
        frameon=False,
        labelcolor=TEXT_COLOR,
    )

    ax.set_title("🥧 Expense Distribution", fontsize=14, fontweight="bold",
                 color=TEXT_COLOR, pad=18)
    fig.tight_layout()
    return fig


# ──────────────────────────────────────────────
# Line Chart — Monthly Expense Trend
# ──────────────────────────────────────────────
def plot_line_chart(data: pd.Series) -> Figure:
    """
    Generate a smooth line chart for monthly expense trends.

    Args:
        data (pd.Series): Indexed by month (YYYY-MM), values are totals.

    Returns:
        Figure: Matplotlib figure ready for Streamlit rendering.
    """
    fig, ax = plt.subplots(figsize=(10, 4.5))
    _apply_dark_style(ax, fig)

    if data.empty:
        ax.text(
            0.5, 0.5, "No data available",
            ha="center", va="center", color=TEXT_COLOR, fontsize=13
        )
        return fig

    x = np.arange(len(data))
    y = data.values

    # Gradient fill under the line
    ax.fill_between(x, y, alpha=0.15, color=ACCENT_COLOR)
    ax.plot(x, y, color=ACCENT_COLOR, linewidth=2.5, zorder=5)
    ax.scatter(x, y, color="#F59E0B", s=60, zorder=6, edgecolors=BG_COLOR, linewidths=1.5)

    # Value annotations
    for i, (xi, yi) in enumerate(zip(x, y)):
        ax.annotate(
            f"₹{yi:,.0f}",
            xy=(xi, yi),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color=TEXT_COLOR,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(data.index, rotation=45, ha="right", fontsize=9)
    ax.set_ylabel("Amount (₹)", fontsize=11)
    ax.set_title("📈 Monthly Expense Trend", fontsize=14, fontweight="bold", pad=15)
    ax.set_xlim(-0.5, len(data) - 0.5)
    fig.tight_layout()
    return fig
