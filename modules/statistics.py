"""Statistical analysis functions for Quantum Coin Flip, Random Bits, and Dice.

Reuses outcome constants from existing quantum modules without modifying them
or generating any random values. All functions validate their inputs strictly
and handle empty datasets safely.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Sequence, Union

from modules.coin_flip import OUTCOME_MAP
from modules.quantum_dice import DICE_OUTCOME_MAP

_VALID_COIN_OUTCOMES = frozenset(OUTCOME_MAP.values())
_VALID_BIT_CHARS = frozenset({"0", "1"})
_DICE_FACES = tuple(sorted(DICE_OUTCOME_MAP.values()))  # (1, 2, 3, 4, 5, 6)
_VALID_DICE_VALUES = frozenset(_DICE_FACES)


def _extract_coin_outcome(item: Union[str, Mapping[str, Any]]) -> str:
    """Validate and extract 'HEADS' or 'TAILS' from a string or flip_coin() dict."""
    if isinstance(item, Mapping):
        if "outcome" not in item:
            raise ValueError(
                f"Coin flip dict must contain an 'outcome' key, got keys {list(item.keys())!r}."
            )
        value = item["outcome"]
    else:
        value = item

    if not isinstance(value, str):
        raise TypeError(
            f"Coin outcome must be a string ('HEADS' or 'TAILS'), got {type(value).__name__}."
        )
    if value not in _VALID_COIN_OUTCOMES:
        raise ValueError(
            f"Invalid coin outcome {value!r}; expected one of {sorted(_VALID_COIN_OUTCOMES)}."
        )
    return value


def _extract_dice_value(item: Union[int, Mapping[str, Any]]) -> int:
    """Validate and extract an integer dice value (1-6) from an int or roll_dice() dict."""
    if isinstance(item, Mapping):
        if "value" not in item:
            raise ValueError(
                f"Dice roll dict must contain a 'value' key, got keys {list(item.keys())!r}."
            )
        value = item["value"]
    else:
        value = item

    # Reject bool explicitly because bool subclasses int in Python
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(
            f"Dice outcome must be an integer (1-6), got {type(value).__name__}."
        )
    if value not in _VALID_DICE_VALUES:
        raise ValueError(
            f"Invalid dice outcome {value}; expected an integer from 1 to 6."
        )
    return value


def calculate_coin_flip_stats(
    outcomes: Sequence[Union[str, Mapping[str, Any]]],
) -> Dict[str, Union[int, float]]:
    """Compute counts and percentages for a sequence of coin flip outcomes.

    Args:
        outcomes: Sequence (e.g., list or tuple) of ``"HEADS"``/``"TAILS"``
            strings or dictionaries returned by ``modules.coin_flip.flip_coin()``.

    Returns:
        Dict[str, Union[int, float]]: Dictionary containing:
            - ``"total_flips"``: Total number of flips.
            - ``"heads_count"``: Count of ``"HEADS"`` outcomes.
            - ``"tails_count"``: Count of ``"TAILS"`` outcomes.
            - ``"heads_percentage"``: Percentage of ``"HEADS"`` (0.0 if empty).
            - ``"tails_percentage"``: Percentage of ``"TAILS"`` (0.0 if empty).

    Raises:
        TypeError: If ``outcomes`` is not a sequence (strings/bytes rejected) or
            contains non-string/non-dict entries.
        ValueError: If any entry is not ``"HEADS"`` or ``"TAILS"``.
    """
    if isinstance(outcomes, (str, bytes)) or not isinstance(outcomes, Sequence):
        raise TypeError(
            f"outcomes must be a sequence (e.g., list or tuple), got {type(outcomes).__name__}."
        )

    total_flips = len(outcomes)
    if total_flips == 0:
        return {
            "total_flips": 0,
            "heads_count": 0,
            "tails_count": 0,
            "heads_percentage": 0.0,
            "tails_percentage": 0.0,
        }

    heads_count = 0
    tails_count = 0
    for item in outcomes:
        outcome = _extract_coin_outcome(item)
        if outcome == "HEADS":
            heads_count += 1
        else:
            tails_count += 1

    return {
        "total_flips": total_flips,
        "heads_count": heads_count,
        "tails_count": tails_count,
        "heads_percentage": (heads_count / total_flips) * 100.0,
        "tails_percentage": (tails_count / total_flips) * 100.0,
    }


def calculate_bit_stats(bit_sequence: str) -> Dict[str, Union[int, float]]:
    """Compute counts and percentages of 0s and 1s in a binary string.

    Args:
        bit_sequence: Binary string consisting only of ``'0'`` and ``'1'``
            characters (e.g., output from ``generate_random_bits()``).

    Returns:
        Dict[str, Union[int, float]]: Dictionary containing:
            - ``"total_bits"``: Total number of bits.
            - ``"zeros_count"``: Count of ``'0'`` bits.
            - ``"ones_count"``: Count of ``'1'`` bits.
            - ``"zeros_percentage"``: Percentage of ``'0'`` bits (0.0 if empty).
            - ``"ones_percentage"``: Percentage of ``'1'`` bits (0.0 if empty).

    Raises:
        TypeError: If ``bit_sequence`` is not a string.
        ValueError: If ``bit_sequence`` contains characters other than ``'0'`` or ``'1'``.
    """
    if not isinstance(bit_sequence, str):
        raise TypeError(
            f"bit_sequence must be a string, got {type(bit_sequence).__name__}."
        )

    invalid_chars = set(bit_sequence) - _VALID_BIT_CHARS
    if invalid_chars:
        raise ValueError(
            f"bit_sequence must contain only '0' and '1', found invalid characters: "
            f"{sorted(invalid_chars)!r}."
        )

    total_bits = len(bit_sequence)
    if total_bits == 0:
        return {
            "total_bits": 0,
            "zeros_count": 0,
            "ones_count": 0,
            "zeros_percentage": 0.0,
            "ones_percentage": 0.0,
        }

    zeros_count = bit_sequence.count("0")
    ones_count = bit_sequence.count("1")

    return {
        "total_bits": total_bits,
        "zeros_count": zeros_count,
        "ones_count": ones_count,
        "zeros_percentage": (zeros_count / total_bits) * 100.0,
        "ones_percentage": (ones_count / total_bits) * 100.0,
    }


def calculate_dice_stats(
    rolls: Sequence[Union[int, Mapping[str, Any]]],
) -> Dict[str, Any]:
    """Compute frequency, percentage, average, and mode for quantum dice rolls.

    Args:
        rolls: Sequence (e.g., list or tuple) of integers from 1 to 6 or
            dictionaries returned by ``modules.quantum_dice.roll_dice()``.

    Returns:
        Dict[str, Any]: Dictionary containing:
            - ``"total_rolls"``: Total number of rolls.
            - ``"frequencies"``: Dict mapping faces 1-6 to integer counts.
            - ``"percentages"``: Dict mapping faces 1-6 to float percentages.
            - ``"average"``: Mean dice value (0.0 if empty).
            - ``"most_frequent"``: Sorted list of face(s) with the highest count
              (empty list if empty). Using a list preserves exact ties.

    Raises:
        TypeError: If ``rolls`` is not a sequence (strings/bytes rejected) or
            contains non-integer/bool/non-dict values.
        ValueError: If any dice value is outside 1-6.
    """
    if isinstance(rolls, (str, bytes)) or not isinstance(rolls, Sequence):
        raise TypeError(
            f"rolls must be a sequence (e.g., list or tuple), got {type(rolls).__name__}."
        )

    frequencies: Dict[int, int] = {face: 0 for face in _DICE_FACES}
    total_rolls = len(rolls)
    if total_rolls == 0:
        return {
            "total_rolls": 0,
            "frequencies": frequencies,
            "percentages": {face: 0.0 for face in _DICE_FACES},
            "average": 0.0,
            "most_frequent": [],
        }

    total_sum = 0
    for item in rolls:
        value = _extract_dice_value(item)
        frequencies[value] += 1
        total_sum += value

    percentages: Dict[int, float] = {
        face: (frequencies[face] / total_rolls) * 100.0 for face in _DICE_FACES
    }
    max_count = max(frequencies.values())
    most_frequent: List[int] = [
        face for face in _DICE_FACES if frequencies[face] == max_count
    ]

    return {
        "total_rolls": total_rolls,
        "frequencies": frequencies,
        "percentages": percentages,
        "average": total_sum / total_rolls,
        "most_frequent": most_frequent,
    }
