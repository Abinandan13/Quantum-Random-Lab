"""Fair six-sided quantum dice simulator built on modules/random_bit_generator.py.

Uses a 3-qubit Hadamard circuit (8 equally likely outcomes: 0 through 7) and
unbiased rejection sampling:
    - 0 ('000') -> Dice 1
    - 1 ('001') -> Dice 2
    - 2 ('010') -> Dice 3
    - 3 ('011') -> Dice 4
    - 4 ('100') -> Dice 5
    - 5 ('101') -> Dice 6
    - 6 ('110') and 7 ('111') -> Rejected; a fresh quantum measurement is taken.

Modulo 6 is intentionally avoided because 8 is not divisible by 6: mapping
0..7 via ``value % 6`` would make Dice 1 and Dice 2 twice as likely (2/8 each)
as Dice 3 through 6 (1/8 each). Rejection sampling gives every face an exact
probability of 1/6.
"""

from __future__ import annotations

from typing import Dict, Optional, Union

from qiskit import QuantumCircuit

from modules.random_bit_generator import (
    build_random_bit_circuit,
    generate_random_bits,
)

DICE_QUBITS = 3
DEFAULT_MAX_ATTEMPTS = 100
_VALID_BITS = frozenset({"0", "1"})

DICE_OUTCOME_MAP: Dict[int, int] = {
    0: 1,
    1: 2,
    2: 3,
    3: 4,
    4: 5,
    5: 6,
}


def build_dice_circuit() -> QuantumCircuit:
    """Build the 3-qubit, 3-classical-bit Hadamard circuit for quantum dice."""
    return build_random_bit_circuit(DICE_QUBITS)


def bits_to_dice_value(bits: str) -> Optional[int]:
    """Convert a 3-bit quantum measurement string to a dice face (1-6) or None.

    Args:
        bits: Exactly 3 binary characters ('0' or '1').

    Returns:
        Optional[int]: Mapped dice value (1-6) when the integer value is 0-5,
            or ``None`` when the value is 6 or 7 (must be rejected and retried).

    Raises:
        TypeError: If ``bits`` is not a string.
        ValueError: If ``bits`` is not exactly 3 binary characters.
    """
    if not isinstance(bits, str):
        raise TypeError(
            f"bits must be a string of length {DICE_QUBITS}, got {type(bits).__name__}."
        )
    if len(bits) != DICE_QUBITS or not set(bits).issubset(_VALID_BITS):
        raise ValueError(
            f"bits must be exactly {DICE_QUBITS} binary characters ('0' or '1'), got {bits!r}."
        )

    raw_value = int(bits, 2)
    return DICE_OUTCOME_MAP.get(raw_value)


def roll_dice(
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
) -> Dict[str, Union[int, str]]:
    """Roll a fair 6-sided quantum die using unbiased rejection sampling.

    Repeatedly executes a fresh 3-qubit quantum measurement via
    ``generate_random_bits(3)``. Outcomes 6 ('110') and 7 ('111') are rejected
    until an outcome in 0..5 is measured, which maps to dice faces 1..6.

    Args:
        max_attempts: Safety cap on consecutive quantum measurement attempts
            (must be a positive integer). Defaults to 100.

    Returns:
        Dict[str, Union[int, str]]: Dictionary containing:
            - ``"value"``: Fair dice outcome (integer from 1 to 6).
            - ``"attempts"``: Total quantum measurements performed (>= 1).
            - ``"bits"``: Accepted 3-bit measurement string ('000'..'101').
            - ``"raw_value"``: Accepted integer value before mapping (0..5).

    Raises:
        TypeError: If ``max_attempts`` is not an integer (booleans rejected).
        ValueError: If ``max_attempts`` is less than 1.
        RuntimeError: If a malformed measurement is returned or ``max_attempts``
            is exceeded without obtaining a valid outcome.
    """
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
        raise TypeError(
            f"max_attempts must be an integer, got {type(max_attempts).__name__}."
        )
    if max_attempts < 1:
        raise ValueError(
            f"max_attempts must be a positive integer (>= 1), got {max_attempts}."
        )

    for attempt in range(1, max_attempts + 1):
        bits = generate_random_bits(DICE_QUBITS)

        try:
            dice_value = bits_to_dice_value(bits)
        except (TypeError, ValueError) as exc:
            raise RuntimeError(f"Invalid quantum dice measurement: {exc}") from exc

        # Reject 6 ('110') and 7 ('111') and perform a fresh quantum measurement
        if dice_value is None:
            continue

        return {
            "value": dice_value,
            "attempts": attempt,
            "bits": bits,
            "raw_value": int(bits, 2),
        }

    raise RuntimeError(
        f"Failed to obtain a valid dice outcome (0-5) within {max_attempts} attempts."
    )
