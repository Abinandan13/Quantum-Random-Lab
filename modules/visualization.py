"""Matplotlib chart generation utilities for quantum experiment statistics.

Uses Matplotlib's object-oriented ``Figure`` and ``FigureCanvasAgg`` API so
charts render reliably in headless environments without mutating global pyplot
state. Saved PNG files default to the project's ``assets/`` directory.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, List, Mapping, Optional, Sequence, Union

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from modules.statistics import (
    calculate_bit_stats,
    calculate_coin_flip_stats,
    calculate_dice_stats,
)

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
DEFAULT_COIN_CHART = ASSETS_DIR / "coin_flip_distribution.png"
DEFAULT_BITS_CHART = ASSETS_DIR / "random_bits_distribution.png"
DEFAULT_DICE_CHART = ASSETS_DIR / "dice_distribution.png"


def _resolve_output_path(output_path: Optional[Union[str, Path]], default: Path) -> Path:
    """Resolve and create the parent directory for a chart output path."""
    target = Path(output_path) if output_path is not None else default
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def _save_bar_chart(
    labels: List[str],
    counts: List[int],
    percentages: List[float],
    title: str,
    xlabel: str,
    ylabel: str,
    colors: List[str],
    expected_value: Optional[float],
    expected_label: Optional[str],
    output_path: Path,
) -> Path:
    """Render and save a futuristic dark-theme bar chart to ``output_path``."""
    fig_bg = "#070C1E"
    ax_bg = "#0B122A"
    text_main = "#F1F5F9"
    text_muted = "#94A3B8"
    grid_color = "#1E293B"
    spine_color = "#334155"

    fig = Figure(figsize=(7.6, 4.7), dpi=160, facecolor=fig_bg)
    FigureCanvasAgg(fig)
    ax = fig.add_subplot(111, facecolor=ax_bg)

    # Subtle outer halo bars for a sleek neon glow feel
    ax.bar(labels, counts, color=colors, alpha=0.22, width=0.61, edgecolor="none", zorder=2)
    bars = ax.bar(
        labels,
        counts,
        color=colors,
        edgecolor="#E0F2FE",
        linewidth=0.75,
        width=0.52,
        alpha=0.95,
        zorder=3,
    )

    max_count = max(counts) if counts else 0
    if expected_value is not None and expected_value > 0:
        ax.axhline(
            expected_value,
            color="#F472B6",
            linestyle="--",
            linewidth=1.45,
            zorder=4,
            label=expected_label or f"Expected ({expected_value:.1f})",
        )
        legend = ax.legend(
            loc="upper right",
            frameon=True,
            facecolor="#0F172A",
            edgecolor="#475569",
            labelcolor=text_main,
            fontsize=9,
        )
        legend.get_frame().set_alpha(0.92)
        y_ceiling = max(max_count, expected_value)
    else:
        y_ceiling = max_count

    ax.set_ylim(0, y_ceiling * 1.28 if y_ceiling > 0 else 1.0)
    ax.set_title(title, fontsize=13.5, fontweight="bold", pad=14, color=text_main)
    ax.set_xlabel(xlabel, fontsize=10.5, labelpad=9, color=text_muted, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=10.5, labelpad=9, color=text_muted, fontweight="bold")
    ax.tick_params(axis="x", colors=text_main, labelsize=10.5)
    ax.tick_params(axis="y", colors=text_muted, labelsize=9.5)
    ax.grid(axis="y", linestyle=":", alpha=0.75, color=grid_color, zorder=1)
    ax.set_axisbelow(True)

    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(spine_color)
        ax.spines[spine].set_linewidth(0.9)

    # Annotate each bar with count and percentage
    label_offset = (y_ceiling * 0.035) if y_ceiling > 0 else 0.035
    for bar, count, pct in zip(bars, counts, percentages):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + label_offset,
            f"{count} ({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color=text_main,
            zorder=5,
        )

    if sum(counts) == 0:
        ax.text(
            0.5,
            0.55,
            "No data recorded yet",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=11,
            color="#64748B",
            style="italic",
        )

    fig.tight_layout()
    fig.savefig(output_path, format="png", dpi=160, facecolor=fig_bg)
    return output_path


def plot_coin_flip_chart(
    outcomes: Sequence[Union[str, Mapping[str, Any]]],
    output_path: Optional[Union[str, Path]] = None,
) -> Path:
    """Create and save a Heads vs Tails bar chart for quantum coin flip results.

    Args:
        outcomes: Sequence of ``"HEADS"``/``"TAILS"`` strings or ``flip_coin()`` dicts.
        output_path: Optional destination path; defaults to
            ``assets/coin_flip_distribution.png``.

    Returns:
        Path: Path to the saved PNG chart.
    """
    stats = calculate_coin_flip_stats(outcomes)
    target = _resolve_output_path(output_path, DEFAULT_COIN_CHART)

    total = int(stats["total_flips"])
    expected = (total / 2.0) if total > 0 else None

    return _save_bar_chart(
        labels=["HEADS", "TAILS"],
        counts=[int(stats["heads_count"]), int(stats["tails_count"])],
        percentages=[float(stats["heads_percentage"]), float(stats["tails_percentage"])],
        title=f"Quantum Coin Flip Distribution (n = {total})",
        xlabel="Outcome",
        ylabel="Frequency",
        colors=["#22D3EE", "#A855F7"],
        expected_value=expected,
        expected_label=f"Expected 50% ({expected:.1f})" if expected is not None else None,
        output_path=target,
    )


def plot_random_bits_chart(
    bit_sequence: str,
    output_path: Optional[Union[str, Path]] = None,
) -> Path:
    """Create and save a 0 vs 1 bar chart for a quantum random bit sequence.

    Args:
        bit_sequence: Binary string consisting only of ``'0'`` and ``'1'`` characters.
        output_path: Optional destination path; defaults to
            ``assets/random_bits_distribution.png``.

    Returns:
        Path: Path to the saved PNG chart.
    """
    stats = calculate_bit_stats(bit_sequence)
    target = _resolve_output_path(output_path, DEFAULT_BITS_CHART)

    total = int(stats["total_bits"])
    expected = (total / 2.0) if total > 0 else None

    return _save_bar_chart(
        labels=["0", "1"],
        counts=[int(stats["zeros_count"]), int(stats["ones_count"])],
        percentages=[float(stats["zeros_percentage"]), float(stats["ones_percentage"])],
        title=f"Quantum Random Bit Distribution (n = {total} bits)",
        xlabel="Bit Value",
        ylabel="Frequency",
        colors=["#06B6D4", "#8B5CF6"],
        expected_value=expected,
        expected_label=f"Expected 50% ({expected:.1f})" if expected is not None else None,
        output_path=target,
    )


def plot_dice_chart(
    rolls: Sequence[Union[int, Mapping[str, Any]]],
    output_path: Optional[Union[str, Path]] = None,
) -> Path:
    """Create and save a frequency bar chart for quantum dice outcomes (1-6).

    Args:
        rolls: Sequence of integers (1-6) or ``roll_dice()`` dicts.
        output_path: Optional destination path; defaults to
            ``assets/dice_distribution.png``.

    Returns:
        Path: Path to the saved PNG chart.
    """
    stats = calculate_dice_stats(rolls)
    target = _resolve_output_path(output_path, DEFAULT_DICE_CHART)

    total = int(stats["total_rolls"])
    average = float(stats["average"])
    expected = (total / 6.0) if total > 0 else None
    faces = [1, 2, 3, 4, 5, 6]

    title = (
        f"Quantum Dice Outcome Distribution (n = {total}, avg = {average:.2f})"
        if total > 0
        else "Quantum Dice Outcome Distribution (n = 0)"
    )

    return _save_bar_chart(
        labels=[str(face) for face in faces],
        counts=[int(stats["frequencies"][face]) for face in faces],
        percentages=[float(stats["percentages"][face]) for face in faces],
        title=title,
        xlabel="Dice Face",
        ylabel="Frequency",
        colors=["#22D3EE", "#38BDF8", "#6366F1", "#8B5CF6", "#A855F7", "#C084FC"],
        expected_value=expected,
        expected_label=f"Expected 1/6 ({expected:.2f})" if expected is not None else None,
        output_path=target,
    )
