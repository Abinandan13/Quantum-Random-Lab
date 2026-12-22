"""Quantum Random Lab — Futuristic Streamlit UI.

Redesigned frontend orchestrating all six pages while preserving every existing
Qiskit backend module, session state structure, statistical calculation, and
Matplotlib visualization function. Quantum measurements execute strictly on
explicit user button clicks — never automatically on page reruns or navigation.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict

import pandas as pd
import streamlit as st

from modules.coin_flip import flip_coin
from modules.quantum_dice import roll_dice
from modules.random_bit_generator import generate_random_bits
from modules.statistics import (
    calculate_bit_stats,
    calculate_coin_flip_stats,
    calculate_dice_stats,
)
from modules.ui_components import (
    PAGE_ICONS,
    inject_global_styles,
    render_architecture_list,
    render_bit_matrix,
    render_circuit_diagram_svg,
    render_coin_stage,
    render_dice_stage,
    render_feature_card,
    render_footer,
    render_hero_banner,
    render_kpi_card,
    render_page_header,
    render_sidebar_brand,
    render_sidebar_telemetry,
    render_tech_badges,
)
from modules.visualization import (
    plot_coin_flip_chart,
    plot_dice_chart,
    plot_random_bits_chart,
)

PROJECT_ROOT = Path(__file__).resolve().parent
ASSETS_DIR = PROJECT_ROOT / "assets"

PAGES = [
    "Home Dashboard",
    "Quantum Coin Flip",
    "Quantum Random Bit Generator",
    "Quantum Dice Simulator",
    "Statistics Dashboard",
    "About Project",
]

BIT_LENGTH_OPTIONS = [1, 8, 16, 32, 64]


def _now_str() -> str:
    """Return the current local timestamp formatted as HH:MM:SS."""
    return datetime.now().strftime("%H:%M:%S")


def init_session_state() -> None:
    """Initialize all Streamlit session state keys once per session."""
    defaults: Dict[str, Any] = {
        "active_page": "Home Dashboard",
        "coin_history": [],
        "latest_coin": None,
        "bit_history": [],
        "latest_bits_entry": None,
        "dice_history": [],
        "latest_dice": None,
        "chart_signatures": {},
        "coin_just_flipped": False,
        "dice_just_rolled": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def clear_all_histories() -> None:
    """Reset all stored experiment histories without invoking any quantum backend."""
    st.session_state.coin_history = []
    st.session_state.latest_coin = None
    st.session_state.bit_history = []
    st.session_state.latest_bits_entry = None
    st.session_state.dice_history = []
    st.session_state.latest_dice = None
    st.session_state.chart_signatures = {}
    st.session_state.coin_just_flipped = False
    st.session_state.dice_just_rolled = False


def render_sidebar() -> str:
    """Render the collapsible glass sidebar navigation and live session telemetry."""
    with st.sidebar:
        render_sidebar_brand()

        selected_page = st.radio(
            "Navigation",
            options=PAGES,
            key="active_page",
            format_func=lambda name: f"{PAGE_ICONS.get(name, '•')}  {name}",
            label_visibility="collapsed",
        )

        total_flips = len(st.session_state.coin_history)
        total_bits = sum(entry["length"] for entry in st.session_state.bit_history)
        total_rolls = len(st.session_state.dice_history)
        render_sidebar_telemetry(total_flips, total_bits, total_rolls)

        st.markdown("")
        if st.button("🗑 Clear Session History", width="stretch", type="secondary"):
            clear_all_histories()
            st.toast("Session histories cleared.")
            st.rerun()

    return selected_page


def render_home_page() -> None:
    """Render the Home Dashboard hero, KPI overview, and module previews."""
    render_hero_banner()

    total_flips = len(st.session_state.coin_history)
    total_bits = sum(entry["length"] for entry in st.session_state.bit_history)
    total_rolls = len(st.session_state.dice_history)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Coin Flips", total_flips, "Single-qubit |0⟩ / |1⟩", accent="cyan")
    with k2:
        render_kpi_card("Quantum Bits", total_bits, "Up to 64 qubits/run", accent="purple")
    with k3:
        render_kpi_card("Dice Rolls", total_rolls, "Unbiased 1–6 sampling", accent="blue")
    with k4:
        render_kpi_card("Backend", "Aer", "Local Qiskit simulator", accent="purple")

    st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)
    render_page_header(
        "Lab Modules",
        "Explore Quantum Experiments",
        "Navigate via the sidebar — quantum circuits run strictly when you press an experiment button.",
    )

    c1, c2 = st.columns(2)
    with c1:
        render_feature_card(
            "🪙",
            "1-Qubit Superposition",
            "Quantum Coin Flip",
            "Places a qubit in equal superposition with a Hadamard gate and collapses it via a single-shot measurement (|0⟩ → HEADS, |1⟩ → TAILS), complete with 3D flip animation.",
            accent="cyan",
        )
        st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
        render_feature_card(
            "🎲",
            "Unbiased 3-Qubit Sampling",
            "Quantum Dice Simulator",
            "Measures 3 qubits (0–7) and discards 6 and 7 via rejection sampling so every face from 1 to 6 occurs with exact 1/6 probability — paired with a 3D tumbling cube.",
            accent="purple",
        )
    with c2:
        render_feature_card(
            "⚡",
            "Multi-Qubit Sequences",
            "Quantum Random Bit Generator",
            "Generates 1, 8, 16, 32, or 64 genuine quantum bits using AerSimulator (automatic exact stabilizer simulation for wider Clifford circuits) with visual bit matrix and one-click copy.",
            accent="purple",
        )
        st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
        render_feature_card(
            "📊",
            "Real-Time Analytics",
            "Statistics Dashboard",
            "Tracks counts, percentages, dice averages, and tied modes across your entire session with dark-theme Matplotlib distribution charts saved inside assets/.",
            accent="cyan",
        )


def render_coin_flip_page() -> None:
    """Render the Quantum Coin Flip page with 3D animation and session history."""
    render_page_header(
        "Single-Qubit Experiment",
        "Quantum Coin Flip",
        "Initializes |0⟩, applies a Hadamard (H) gate, and collapses the qubit with shots = 1.",
    )

    ctrl1, ctrl2, ctrl3 = st.columns([1.25, 0.85, 1.15])
    with ctrl1:
        flip_single = st.button("Flip Coin", type="primary", width="stretch")
    with ctrl2:
        batch_count = st.number_input(
            "Batch flips",
            min_value=2,
            max_value=50,
            value=5,
            step=1,
            label_visibility="collapsed",
        )
    with ctrl3:
        flip_batch = st.button(f"Flip {int(batch_count)} Times", width="stretch")

    flips_to_run = 1 if flip_single else (int(batch_count) if flip_batch else 0)
    if flips_to_run > 0:
        try:
            with st.spinner(
                "Collapsing quantum superposition..."
                if flips_to_run == 1
                else f"Executing {flips_to_run} single-shot quantum flips..."
            ):
                for _ in range(flips_to_run):
                    result = flip_coin()
                    record = {
                        "flip": len(st.session_state.coin_history) + 1,
                        "bit": result["bit"],
                        "outcome": result["outcome"],
                        "timestamp": _now_str(),
                    }
                    st.session_state.coin_history.append(record)
                    st.session_state.latest_coin = record
            st.session_state.coin_just_flipped = True
        except Exception as exc:
            st.error(f"Quantum coin flip failed: {exc}")

    # Consume animation flag so revisiting the page doesn't replay the spin
    animate_now = bool(st.session_state.coin_just_flipped)
    st.session_state.coin_just_flipped = False

    render_coin_stage(st.session_state.latest_coin, animate=animate_now)

    stats = calculate_coin_flip_stats(st.session_state.coin_history)
    m1, m2, m3 = st.columns(3)
    with m1:
        render_kpi_card("Total Flips", int(stats["total_flips"]), "Session measurements", accent="blue")
    with m2:
        render_kpi_card(
            "HEADS (|0⟩)",
            int(stats["heads_count"]),
            f"{stats['heads_percentage']:.1f}% of flips",
            accent="cyan",
        )
    with m3:
        render_kpi_card(
            "TAILS (|1⟩)",
            int(stats["tails_count"]),
            f"{stats['tails_percentage']:.1f}% of flips",
            accent="purple",
        )

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
    st.markdown("#### Measurement History")
    if st.session_state.coin_history:
        df = pd.DataFrame(reversed(st.session_state.coin_history)).rename(
            columns={
                "flip": "Flip #",
                "bit": "Measured Bit",
                "outcome": "Outcome",
                "timestamp": "Time",
            }
        )
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("Your quantum coin flip history will appear here after your first flip.")


def render_random_bits_page() -> None:
    """Render the Quantum Random Bit Generator page with glowing bit matrix and copy output."""
    render_page_header(
        "Multi-Qubit Register",
        "Quantum Random Bit Generator",
        "Applies Hadamard gates to N qubits in parallel and measures every qubit in little-endian order.",
    )

    col_sel, col_btn, col_note = st.columns([1.2, 1.15, 2.15])
    with col_sel:
        selected_bits = st.selectbox(
            "Number of bits",
            options=BIT_LENGTH_OPTIONS,
            index=1,  # Default: 8 bits
        )
    with col_btn:
        st.markdown("<div style='height: 1.72rem;'></div>", unsafe_allow_html=True)
        generate_clicked = st.button("Generate Bits", type="primary", width="stretch")
    with col_note:
        st.markdown("<div style='height: 1.72rem;'></div>", unsafe_allow_html=True)
        st.caption(
            "Uses default AerSimulator up to 29 qubits and exact Aer stabilizer simulation for 32–64 qubits."
        )

    if generate_clicked:
        try:
            with st.spinner(f"Simulating {selected_bits}-qubit Hadamard register..."):
                bitstring = generate_random_bits(int(selected_bits))
                bit_stats = calculate_bit_stats(bitstring)
                entry = {
                    "run": len(st.session_state.bit_history) + 1,
                    "length": int(selected_bits),
                    "bits": bitstring,
                    "zeros": int(bit_stats["zeros_count"]),
                    "ones": int(bit_stats["ones_count"]),
                    "zeros_pct": float(bit_stats["zeros_percentage"]),
                    "ones_pct": float(bit_stats["ones_percentage"]),
                    "timestamp": _now_str(),
                }
                st.session_state.bit_history.append(entry)
                st.session_state.latest_bits_entry = entry
        except Exception as exc:
            st.error(f"Random bit generation failed: {exc}")

    latest = st.session_state.latest_bits_entry
    if latest is not None:
        st.markdown(f"#### Quantum Bit Register — Run #{latest['run']}")
        render_bit_matrix(latest["bits"])

        st.caption("Copy-friendly raw binary output (click the copy icon in the top-right corner):")
        st.code(latest["bits"], language=None, wrap_lines=True)

        m1, m2, m3 = st.columns(3)
        with m1:
            render_kpi_card("Sequence Length", f"{latest['length']} bits", "Qiskit little-endian", accent="blue")
        with m2:
            render_kpi_card("Zeros ('0')", latest["zeros"], f"{latest['zeros_pct']:.1f}%", accent="cyan")
        with m3:
            render_kpi_card("Ones ('1')", latest["ones"], f"{latest['ones_pct']:.1f}%", accent="purple")
    else:
        st.info(
            "Choose a bit length (1, 8, 16, 32, or 64) and click **Generate Bits** "
            "to sample a quantum binary sequence."
        )

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
    st.markdown("#### Generation History")
    if st.session_state.bit_history:
        rows = [
            {
                "Run #": entry["run"],
                "Length": entry["length"],
                "Zeros": entry["zeros"],
                "Ones": entry["ones"],
                "Binary String": entry["bits"],
                "Time": entry["timestamp"],
            }
            for entry in reversed(st.session_state.bit_history)
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    else:
        st.info("Generated binary sequences from this session will be listed here.")


def render_dice_page() -> None:
    """Render the Quantum Dice Simulator page with 3D tumbling cube and history."""
    render_page_header(
        "Unbiased Rejection Sampling",
        "Quantum Dice Simulator",
        "Measures 3 qubits (0–7) and rejects 6 or 7 so every face (1–6) has an exact 1/6 probability.",
    )

    ctrl1, ctrl2, ctrl3 = st.columns([1.25, 0.85, 1.15])
    with ctrl1:
        roll_single = st.button("Roll Dice", type="primary", width="stretch")
    with ctrl2:
        batch_rolls = st.number_input(
            "Batch rolls",
            min_value=2,
            max_value=30,
            value=5,
            step=1,
            label_visibility="collapsed",
        )
    with ctrl3:
        roll_batch = st.button(f"Roll {int(batch_rolls)} Times", width="stretch")

    rolls_to_run = 1 if roll_single else (int(batch_rolls) if roll_batch else 0)
    if rolls_to_run > 0:
        try:
            with st.spinner(
                "Measuring 3-qubit quantum die..."
                if rolls_to_run == 1
                else f"Executing {rolls_to_run} unbiased quantum dice rolls..."
            ):
                for _ in range(rolls_to_run):
                    result = roll_dice()
                    record = {
                        "roll": len(st.session_state.dice_history) + 1,
                        "value": int(result["value"]),
                        "bits": str(result["bits"]),
                        "raw_value": int(result["raw_value"]),
                        "attempts": int(result["attempts"]),
                        "timestamp": _now_str(),
                    }
                    st.session_state.dice_history.append(record)
                    st.session_state.latest_dice = record
            st.session_state.dice_just_rolled = True
        except Exception as exc:
            st.error(f"Quantum dice roll failed: {exc}")

    animate_now = bool(st.session_state.dice_just_rolled)
    st.session_state.dice_just_rolled = False

    render_dice_stage(st.session_state.latest_dice, animate=animate_now)

    stats = calculate_dice_stats(st.session_state.dice_history)
    avg_attempts = (
        sum(r["attempts"] for r in st.session_state.dice_history) / stats["total_rolls"]
        if stats["total_rolls"] > 0
        else 0.0
    )
    m1, m2, m3 = st.columns(3)
    with m1:
        render_kpi_card("Total Rolls", int(stats["total_rolls"]), "Fair 1–6 outcomes", accent="blue")
    with m2:
        render_kpi_card(
            "Average Value",
            f"{stats['average']:.2f}" if stats["total_rolls"] > 0 else "—",
            "Theoretical mean: 3.50",
            accent="cyan",
        )
    with m3:
        render_kpi_card(
            "Avg Attempts / Roll",
            f"{avg_attempts:.2f}" if stats["total_rolls"] > 0 else "—",
            "Theoretical mean: 1.33",
            accent="purple",
        )

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
    st.markdown("#### Roll History")
    if st.session_state.dice_history:
        df = pd.DataFrame(reversed(st.session_state.dice_history)).rename(
            columns={
                "roll": "Roll #",
                "value": "Dice Value",
                "bits": "Accepted Bits",
                "raw_value": "Raw Int (0–5)",
                "attempts": "Attempts",
                "timestamp": "Time",
            }
        )
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("Your quantum dice roll history will appear here after your first roll.")


def _get_chart_bytes(
    key: str,
    signature: Any,
    generator_fn: Callable[..., Path],
    default_path: Path,
) -> bytes:
    """Regenerate a dark-theme PNG chart in assets/ only when session data changes."""
    if st.session_state.chart_signatures.get(key) != signature or not default_path.exists():
        saved_path = generator_fn(output_path=default_path)
        st.session_state.chart_signatures[key] = signature
        return saved_path.read_bytes()
    return default_path.read_bytes()


def render_statistics_page() -> None:
    """Render the Statistics Dashboard with live KPIs and dark-theme Matplotlib charts."""
    render_page_header(
        "Session Analytics",
        "Statistics Dashboard",
        "Distributions, percentages, and summary statistics computed directly from your Qiskit experiments.",
    )

    coin_history = st.session_state.coin_history
    bit_history = st.session_state.bit_history
    dice_history = st.session_state.dice_history

    coin_stats = calculate_coin_flip_stats(coin_history)
    combined_bits = "".join(entry["bits"] for entry in bit_history)
    dice_stats = calculate_dice_stats(dice_history)

    top1, top2, top3 = st.columns(3)
    with top1:
        render_kpi_card("Total Coin Flips", int(coin_stats["total_flips"]), "Expected split: 50% / 50%", accent="cyan")
    with top2:
        render_kpi_card("Total Random Bits", len(combined_bits), f"{len(bit_history)} generation run(s)", accent="purple")
    with top3:
        render_kpi_card("Total Dice Rolls", int(dice_stats["total_rolls"]), "Expected face share: 16.7%", accent="blue")

    st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)

    # 1. Coin Flip Distribution
    st.markdown("### 🪙 Coin Flip Distribution")
    try:
        c_left, c_right = st.columns([1, 1.75])
        with c_left:
            if coin_stats["total_flips"] == 0:
                st.info("No coin flips recorded in this session yet.")
            render_kpi_card(
                "HEADS (|0⟩)",
                int(coin_stats["heads_count"]),
                f"{coin_stats['heads_percentage']:.1f}%",
                accent="cyan",
            )
            st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
            render_kpi_card(
                "TAILS (|1⟩)",
                int(coin_stats["tails_count"]),
                f"{coin_stats['tails_percentage']:.1f}%",
                accent="purple",
            )
        with c_right:
            coin_sig = ("v2", tuple((r["flip"], r["outcome"]) for r in coin_history))
            coin_png = _get_chart_bytes(
                "coin",
                coin_sig,
                lambda output_path: plot_coin_flip_chart(coin_history, output_path=output_path),
                ASSETS_DIR / "coin_flip_distribution.png",
            )
            st.image(coin_png, width="stretch")
    except Exception as exc:
        st.error(f"Could not compute or render coin flip statistics: {exc}")

    st.markdown("---")

    # 2. Random Bit Distribution
    st.markdown("### ⚡ Random Bit Distribution")
    try:
        scope = st.radio(
            "Bit statistics scope",
            options=["All Session Bits", "Latest Sequence Only"],
            horizontal=True,
            key="bit_stats_scope",
        )
        if scope == "Latest Sequence Only" and st.session_state.latest_bits_entry is not None:
            active_bits = st.session_state.latest_bits_entry["bits"]
        elif scope == "Latest Sequence Only":
            active_bits = ""
        else:
            active_bits = combined_bits

        bit_stats = calculate_bit_stats(active_bits)
        b_left, b_right = st.columns([1, 1.75])
        with b_left:
            if bit_stats["total_bits"] == 0:
                st.info("No random bits recorded for the selected scope yet.")
            render_kpi_card("Total Bits", int(bit_stats["total_bits"]), scope, accent="blue")
            st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
            render_kpi_card(
                "Zeros ('0')",
                int(bit_stats["zeros_count"]),
                f"{bit_stats['zeros_percentage']:.1f}%",
                accent="cyan",
            )
            st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
            render_kpi_card(
                "Ones ('1')",
                int(bit_stats["ones_count"]),
                f"{bit_stats['ones_percentage']:.1f}%",
                accent="purple",
            )
        with b_right:
            bits_sig = ("v2", scope, active_bits)
            bits_png = _get_chart_bytes(
                "bits",
                bits_sig,
                lambda output_path: plot_random_bits_chart(active_bits, output_path=output_path),
                ASSETS_DIR / "random_bits_distribution.png",
            )
            st.image(bits_png, width="stretch")
    except Exception as exc:
        st.error(f"Could not compute or render random bit statistics: {exc}")

    st.markdown("---")

    # 3. Dice Distribution
    st.markdown("### 🎲 Dice Outcome Distribution")
    try:
        d_left, d_right = st.columns([1, 1.75])
        with d_left:
            if dice_stats["total_rolls"] == 0:
                st.info("No dice rolls recorded in this session yet.")
                mode_display = "—"
                avg_display = "0.00"
            else:
                mode_display = ", ".join(str(face) for face in dice_stats["most_frequent"])
                avg_display = f"{dice_stats['average']:.2f}"

            render_kpi_card("Average Value", avg_display, "Theoretical: 3.50", accent="cyan")
            st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
            render_kpi_card("Most Frequent", mode_display, "Mode (ties preserved)", accent="purple")
            st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

            freq_rows = [
                {
                    "Face": face,
                    "Count": dice_stats["frequencies"][face],
                    "Percentage": f"{dice_stats['percentages'][face]:.1f}%",
                }
                for face in range(1, 7)
            ]
            st.dataframe(pd.DataFrame(freq_rows), width="stretch", hide_index=True)
        with d_right:
            dice_sig = ("v2", tuple((r["roll"], r["value"]) for r in dice_history))
            dice_png = _get_chart_bytes(
                "dice",
                dice_sig,
                lambda output_path: plot_dice_chart(dice_history, output_path=output_path),
                ASSETS_DIR / "dice_distribution.png",
            )
            st.image(dice_png, width="stretch")
    except Exception as exc:
        st.error(f"Could not compute or render dice statistics: {exc}")


def render_about_page() -> None:
    """Render the About Project page with quantum concepts, circuit SVGs, and architecture."""
    render_page_header(
        "Documentation",
        "About Quantum Random Lab",
        "How superposition, Hadamard gates, measurement collapse, and rejection sampling power every result.",
    )

    c1, c2 = st.columns(2)
    with c1:
        render_feature_card(
            "⚛",
            "Quantum Theory",
            "What Quantum Randomness Means",
            "Classical software uses deterministic pseudorandom formulas (PRNGs). In quantum mechanics, measuring a qubit in superposition is inherently probabilistic. Qiskit Aer simulates those quantum measurement probabilities locally on your computer.",
            accent="cyan",
        )
        st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
        render_feature_card(
            "📡",
            "State Collapse",
            "How Measurement Produces Random Bits",
            "Measuring a qubit in equal superposition collapses it irreversibly to |0⟩ (bit 0) or |1⟩ (bit 1). Measuring N independent qubits yields an N-bit sequence in Qiskit's little-endian order: c[n-1] … c[1] c[0].",
            accent="purple",
        )
    with c2:
        render_feature_card(
            "H",
            "Superposition Gate",
            "How the Hadamard Gate Works",
            "Every qubit begins in the ground state |0⟩. Applying the Hadamard gate places it into an equal superposition where |0⟩ and |1⟩ each have probability (1/√2)² = 50%.",
            accent="purple",
        )
        st.latex(r"H|0\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}}")
        st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)
        render_feature_card(
            "⚖",
            "Fairness Guarantee",
            "Unbiased Rejection Sampling for Dice",
            "Three qubits produce 2³ = 8 equally likely integers (0–7). Using modulo 6 would bias faces 1 and 2 (2/8 each vs. 1/8 for 3–6). Rejecting 6 (|110⟩) and 7 (|111⟩) gives every face an exact 1/6 probability (avg 1.33 attempts/roll).",
            accent="cyan",
        )

    st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)
    st.markdown("### Quantum Circuit Schematics")
    s1, s2 = st.columns(2)
    with s1:
        st.caption("Single-Qubit Coin Flip Circuit (1 qubit, 1 classical bit)")
        render_circuit_diagram_svg("coin")
    with s2:
        st.caption("Three-Qubit Fair Dice Circuit (3 qubits, 3 classical bits)")
        render_circuit_diagram_svg("dice")

    st.markdown("<div style='height: 1.1rem;'></div>", unsafe_allow_html=True)
    st.markdown("### Technology Stack")
    render_tech_badges(["Python 3.14", "Qiskit", "Qiskit Aer", "Streamlit", "Matplotlib", "NumPy"])

    st.markdown("### System Architecture")
    render_architecture_list(
        [
            ("modules/quantum_engine.py", "Single-qubit Hadamard circuit builder & AerSimulator execution."),
            ("modules/coin_flip.py", "Single-shot coin flip mapping (0 → HEADS, 1 → TAILS)."),
            ("modules/random_bit_generator.py", "N-qubit binary sequences (exact stabilizer backend above 29 qubits)."),
            ("modules/quantum_dice.py", "3-qubit fair die simulator with unbiased rejection sampling."),
            ("modules/statistics.py", "Counts, percentages, dice averages, and tied mode detection."),
            ("modules/visualization.py", "Dark-theme Matplotlib distribution charts saved to assets/."),
            ("modules/ui_components.py", "Centralized CSS, glass cards, 3D coin/dice stages, and SVGs."),
            ("app.py", "Six-page interactive Streamlit dashboard with persistent session state."),
        ]
    )


def main() -> None:
    """Configure Streamlit page, inject global styles, and route to the active page."""
    st.set_page_config(
        page_title="Quantum Random Lab — Coin Flip & RNG",
        page_icon="⚛",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_global_styles()
    init_session_state()

    page = render_sidebar()
    if page == "Home Dashboard":
        render_home_page()
    elif page == "Quantum Coin Flip":
        render_coin_flip_page()
    elif page == "Quantum Random Bit Generator":
        render_random_bits_page()
    elif page == "Quantum Dice Simulator":
        render_dice_page()
    elif page == "Statistics Dashboard":
        render_statistics_page()
    elif page == "About Project":
        render_about_page()

    render_footer()


if __name__ == "__main__":
    main()
