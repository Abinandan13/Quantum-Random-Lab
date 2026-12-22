# Quantum Random Lab — Quantum Coin Flip & Random Number Generator

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Qiskit](https://img.shields.io/badge/Qiskit-2.6.3-6929C4?logo=qiskit&logoColor=white)](https://qiskit.org/)
[![Qiskit Aer](https://img.shields.io/badge/Qiskit%20Aer-0.18.4-22D3EE)](https://qiskit.github.io/qiskit-aer/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68.0-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Level](https://img.shields.io/badge/Level-Beginner-10B981)](#)

An interactive quantum-computing web application built with **Qiskit**, **Qiskit Aer**, **Streamlit**, and **Matplotlib** that demonstrates genuine simulated quantum randomness through a coin flip simulator, multi-qubit random bit generator, unbiased quantum dice simulator, and live analytics dashboard.

---

## Project Level

**Beginner** — Designed as a structured, modular internship project introducing quantum circuits, superposition, measurement collapse, unbiased rejection sampling, statistical analysis, and interactive dashboard development.

---

## Problem Statement

Classical computers generate randomness using **pseudorandom number generators (PRNGs)**—deterministic mathematical algorithms that produce repeatable sequences when given the same seed. For educational exploration and cryptographic intuition, learners benefit from seeing how quantum mechanics produces fundamentally probabilistic outcomes through superposition and projective measurement.

This project solves that problem locally (without requiring cloud quantum hardware or Google Colab) by building a modular, testable, browser-based **Quantum Random Lab** powered entirely by real Qiskit quantum circuits executed on `AerSimulator`.

---

## Project Overview

Quantum Random Lab separates quantum logic, statistical analytics, chart generation, and frontend UI into clean, independent Python modules:

1. **Module 1 — Environment & Project Setup:** Isolated Windows virtual environment (`.venv`) and pinned dependencies (`requirements.txt`).
2. **Module 2 — Quantum Circuit Engine (`modules/quantum_engine.py`):** Reusable 1-qubit Hadamard circuit builder, `AerSimulator` execution, and ASCII circuit diagram rendering.
3. **Module 3 — Quantum Coin Flip (`modules/coin_flip.py`):** Single-shot quantum measurement (`shots=1`) mapped cleanly to `HEADS` (`|0⟩`) and `TAILS` (`|1⟩`).
4. **Module 4 — Quantum Random Bit Generator (`modules/random_bit_generator.py`):** Multi-qubit Hadamard register generating binary strings of length `1`, `8`, `16`, `32`, or `64` (and beyond via Aer's exact stabilizer simulator).
5. **Module 5 — Quantum Dice Simulator (`modules/quantum_dice.py`):** Fair 6-sided quantum die using a 3-qubit circuit and unbiased rejection sampling (never modulo 6).
6. **Module 6 — Statistics & Visualization (`modules/statistics.py`, `modules/visualization.py`):** Exact counts, percentages, dice averages, tied-mode detection, and dark-theme Matplotlib charts saved to `assets/`.
7. **Module 7 — Futuristic Streamlit Dashboard (`app.py`, `modules/ui_components.py`):** Six-page dark midnight navy / electric purple / cyan glassmorphism web interface with session persistence and 3D coin/dice animations.

> **Important Guarantee:** No Python `random` or NumPy random generators are used anywhere in this project. Every coin flip, bit sequence, and dice roll originates from a Qiskit circuit measurement executed on `AerSimulator`. Quantum operations run **strictly** when a user clicks an action button—never automatically on page reload or navigation.

---

## Features

### 1. Quantum Coin Flip
- Single-shot (`shots=1`) execution of a 1-qubit Hadamard circuit.
- Maps `|0⟩ → HEADS` and `|1⟩ → TAILS` with strict outcome validation.
- Supports single flips and batch flips (2–50 flips per click).
- Interactive 3D metallic coin animation that replays cleanly even on consecutive identical outcomes.
- Displays measured qubit state, timestamp, running percentages, and full session history.

### 2. Quantum Random Bit Generator
- Generates binary strings of selectable length: **1, 8, 16, 32, or 64 bits**.
- Visualizes results as a glowing cyan (`0`) / purple (`1`) bit-register matrix.
- Provides a copy-friendly raw binary output block with one-click copy.
- Automatically switches to `AerSimulator(method="stabilizer")` for circuits wider than the default statevector qubit limit (29 qubits on the development machine).
- Displays zero/one counts, percentages, and session generation history.

### 3. Quantum Dice Simulator
- Builds a 3-qubit, 3-classical-bit Hadamard circuit producing 8 equally likely integers (`0`–`7`).
- Applies **unbiased rejection sampling**: `0–5` map to dice faces `1–6`, while `6` (`|110⟩`) and `7` (`|111⟩`) are discarded and re-measured.
- Avoids modulo 6 bias completely (exact `1/6` probability per face; theoretical average `1.33` attempts/roll).
- Features a 3D tumbling cube animation that lands on the actual measured face.
- Shows accepted bits, raw integer, attempts/retry count, and complete roll history.

### 4. Statistics and Visualizations
- Computes live session statistics for coin flips, random bits (all session bits or latest sequence only), and dice rolls (frequency table, percentages, mean, and tied mode).
- Renders high-resolution (160 DPI) dark-theme Matplotlib bar charts with subtle neon glow halos, count/percentage labels, and dashed theoretical expectation lines.
- Saves charts inside `assets/` and caches them per session data signature to avoid redundant redraws.

| Coin Flip Distribution | Random Bit Distribution | Dice Outcome Distribution |
| :---: | :---: | :---: |
| ![Coin Flip Chart](assets/coin_flip_distribution.png) | ![Random Bits Chart](assets/random_bits_distribution.png) | ![Dice Chart](assets/dice_distribution.png) |

---

## Quantum Computing Concepts Used

- **Qubits & Basis States:** Quantum bits initialized in the ground state `|0⟩`.
- **Superposition & Hadamard (H) Gate:** Applying the Hadamard gate transforms `|0⟩` into an equal superposition:
  $$H|0\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}}$$
  giving both `|0⟩` and `|1⟩` an exact measurement probability of $(1/\sqrt{2})^2 = 50\%$.
- **Projective Measurement & State Collapse:** Measuring a qubit in the computational basis collapses its state irreversibly to `0` or `1`.
- **Qiskit Little-Endian Bit Ordering:** Multi-qubit measurement strings are returned as `c[n-1] c[n-2] ... c[1] c[0]`, where the rightmost character corresponds to qubit `q[0]`.
- **Stabilizer Simulation (Clifford Circuits):** Because Hadamard-and-measurement circuits are purely Clifford, Qiskit Aer's `method="stabilizer"` backend simulates 32- and 64-qubit circuits exactly in polynomial time and memory.
- **Unbiased Rejection Sampling:** Discarding out-of-range outcomes (`6` and `7`) from 3-qubit uniform samples guarantees a strictly uniform 6-sided die distribution.

---

## Technologies Used

- **Python 3.14** (64-bit, Windows)
- **Qiskit** (`2.6.3`) — quantum circuit construction and transpilation
- **Qiskit Aer** (`0.18.4`) — local `AerSimulator` (statevector & stabilizer backends)
- **Streamlit** (`1.68.0`) — interactive multi-page web dashboard
- **Matplotlib** (`3.11.2`) — dark-theme scientific distribution charts
- **NumPy** (`2.5.5`) — numerical computing dependency
- **Pandas** (`3.1.2`) — structured session history and frequency tables
- **HTML / CSS / SVG** — glassmorphism styling, circuit schematics, and 3D coin/dice animations

---

## Installation Instructions

### Prerequisites
- Windows 10/11 (or macOS/Linux with adapted venv activation commands)
- Python 3.11+ (built and tested on Python 3.14.10)
- Git

### Setup (Windows PowerShell)

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/Abinandan13/Quantum-Random-Lab.git
   cd Quantum-Random-Lab
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install pinned dependencies:**
   ```powershell
   python -m pip install -r requirements.txt
   ```

---

## How to Run the Streamlit Application

With `.venv` activated (or using the explicit interpreter path on Windows):

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The dashboard will open at **`http://localhost:8501`**.

> **Windows Tip:** Using `python -m streamlit run app.py` avoids a known launcher quirk with `.venv\Scripts\streamlit.exe` on some Windows Python installations.

---

## How to Execute All Test Files

Each backend module includes a standalone verification script covering core logic, controlled mappings, rejection sampling, invalid inputs, and edge cases:

```powershell
.\.venv\Scripts\python.exe test_quantum_engine.py
.\.venv\Scripts\python.exe test_coin_flip.py
.\.venv\Scripts\python.exe test_random_bit_generator.py
.\.venv\Scripts\python.exe test_quantum_dice.py
.\.venv\Scripts\python.exe test_statistics.py
```

| Test Script | Coverage |
| :--- | :--- |
| `test_quantum_engine.py` | 1-qubit circuit structure, text diagram, 1000-shot & 1-shot simulation, error handling |
| `test_coin_flip.py` | `'0'→HEADS` / `'1'→TAILS` mapping, invalid payloads, 12 live single-shot flips |
| `test_random_bit_generator.py` | 4-qubit diagram, lengths `1, 8, 16, 32, 64`, repeated runs, stabilizer fallback, error checks |
| `test_quantum_dice.py` | 3-qubit diagram, all 6 mappings, rejection sampling (`6`/`7` retries), 20 live rolls |
| `test_statistics.py` | Controlled coin/bit/dice math, ties, empty/invalid inputs, PNG generation |

---

## Project Folder Structure

```text
Quantum-Random-Lab/
├── .streamlit/
│   └── config.toml                 # Dark theme and server port configuration
├── assets/
│   ├── coin_flip_distribution.png  # Generated Heads vs Tails chart
│   ├── dice_distribution.png       # Generated 1–6 dice frequency chart
│   └── random_bits_distribution.png# Generated 0 vs 1 distribution chart
├── modules/
│   ├── quantum_engine.py           # Core Qiskit circuit builder & AerSimulator runner
│   ├── coin_flip.py                # Single-shot quantum coin flip logic
│   ├── random_bit_generator.py     # Multi-qubit random binary sequence generator
│   ├── quantum_dice.py             # Fair 6-sided quantum die (rejection sampling)
│   ├── statistics.py               # Statistical metrics & input validators
│   ├── visualization.py            # Dark-theme Matplotlib chart generators
│   └── ui_components.py            # Centralized CSS, glass cards, 3D animations & SVGs
├── app.py                          # Six-page Streamlit dashboard entry point
├── requirements.txt                # Pinned Python package dependencies
├── test_quantum_engine.py          # Module 2 tests
├── test_coin_flip.py               # Module 3 tests
├── test_random_bit_generator.py    # Module 4 tests
├── test_quantum_dice.py            # Module 5 tests
├── test_statistics.py              # Module 6 tests
├── .gitignore                      # Excludes venvs, caches, secrets & temp files
└── README.md                       # Project documentation
```

---

## Challenges and Learnings

- **Statevector Qubit Limit on Local Hardware:** Default `AerSimulator()` hit a 29-qubit memory limit when attempting 32- and 64-bit random sequences (`CircuitTooWideForTarget`). Learning about Clifford circuits led to routing wider circuits cleanly to `AerSimulator(method="stabilizer")`, which supports thousands of qubits exactly.
- **Avoiding Modulo Bias in Quantum Dice:** Mapping 8 uniform 3-qubit states (`0–7`) with `% 6` biases faces 1 and 2 (`2/8` vs. `1/8`). Implementing rejection sampling with a `max_attempts` safeguard achieved mathematically fair outcomes.
- **Preventing Unwanted Re-Execution in Streamlit:** Streamlit re-runs scripts on every widget interaction. Structuring execution strictly behind button handlers and caching chart PNGs via session signatures prevented accidental quantum executions and improved responsiveness.
- **Replaying CSS Animations in React-Based UIs:** Generating per-run dynamic `@keyframes` names ensured the 3D coin spin and 3D dice tumble replay smoothly even for consecutive identical outcomes.
- **Windows Application Control Note:** On Windows environments with strict Smart App Control / WDAC policies, Qiskit's native `_accelerate.pyd` DLL may require policy allowance before live simulations execute.

---

## Future Enhancements

- Integration with real IBM Quantum hardware backends (`qiskit-ibm-runtime`) with API token configuration via `.streamlit/secrets.toml`.
- Statistical randomness quality tests (e.g., Chi-Square goodness-of-fit, runs test, Shannon entropy, and NIST-style basic checks).
- Interactive custom-sided quantum dice (`d4`, `d8`, `d10`, `d12`, `d20`) with generalized rejection sampling.
- Downloadable CSV/JSON export for experiment histories and random bit keys.
- Live Bloch sphere visualization and multi-shot probability histograms.
- Side-by-side comparison mode between simulated quantum randomness and classical PRNGs.

---

## Author

- **Author:** Abinandan S
- **GitHub:** [@Abinandan13](https://github.com/Abinandan13)
- **Repository:** [Quantum-Random-Lab](https://github.com/Abinandan13/Quantum-Random-Lab)
