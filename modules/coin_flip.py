"""Quantum coin flip logic built on top of modules/quantum_engine.py.

Each coin flip performs a single-shot quantum measurement (shots=1) using the
local Qiskit Aer simulator and maps the collapsed qubit state to HEADS or TAILS:
    - '0' -> 'HEADS'
    - '1' -> 'TAILS'
"""

from __future__ import annotations

from typing import Dict

from modules.quantum_engine import run_simulation

OUTCOME_MAP: Dict[str, str] = {
    "0": "HEADS",
    "1": "TAILS",
}


def map_measurement_to_outcome(bit: str) -> str:
    """Map a single-qubit measurement bitstring to a coin flip outcome.

    Args:
        bit: Measured qubit state as a string ('0' or '1').

    Returns:
        str: 'HEADS' for '0', 'TAILS' for '1'.

    Raises:
        TypeError: If ``bit`` is not a string.
        ValueError: If ``bit`` is not '0' or '1'.
    """
    if not isinstance(bit, str):
        raise TypeError(
            f"Measurement bit must be a string ('0' or '1'), got {type(bit).__name__}."
        )
    if bit not in OUTCOME_MAP:
        raise ValueError(
            f"Unexpected measurement bit {bit!r}; expected '0' or '1'."
        )
    return OUTCOME_MAP[bit]


def flip_coin() -> Dict[str, str]:
    """Perform a single quantum coin flip using one simulator measurement.

    Executes the single-qubit Hadamard circuit with ``shots=1`` via
    ``run_simulation`` and returns both the raw measured bit and the mapped
    coin outcome.

    Returns:
        Dict[str, str]: Dictionary containing:
            - ``"bit"``: Measured quantum state ('0' or '1').
            - ``"outcome"``: Mapped coin result ('HEADS' or 'TAILS').

    Raises:
        RuntimeError: If the simulation returns unexpected measurement data.
    """
    counts = run_simulation(shots=1)

    if not isinstance(counts, dict) or len(counts) != 1:
        raise RuntimeError(
            f"Expected exactly 1 measurement outcome for shots=1, got {counts!r}."
        )

    measured_bit, count = next(iter(counts.items()))
    if count != 1:
        raise RuntimeError(
            f"Expected measurement count of 1 for shots=1, got {counts!r}."
        )

    try:
        outcome = map_measurement_to_outcome(measured_bit)
    except (TypeError, ValueError) as exc:
        raise RuntimeError(f"Invalid quantum measurement result: {exc}") from exc

    return {"bit": measured_bit, "outcome": outcome}
