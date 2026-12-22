"""Standalone test script for modules/quantum_dice.py."""

import sys
from unittest.mock import patch

from modules.quantum_dice import (
    DICE_QUBITS,
    bits_to_dice_value,
    build_dice_circuit,
    roll_dice,
)
from modules.quantum_engine import get_circuit_diagram

NUM_ROLLS = 20


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=== Quantum Dice Simulator Test ===")

    # 1. Verify 3-qubit, 3-classical-bit circuit structure and diagram
    circuit = build_dice_circuit()
    assert circuit.num_qubits == DICE_QUBITS == 3
    assert circuit.num_clbits == DICE_QUBITS == 3
    ops = circuit.count_ops()
    assert ops.get("h") == 3
    assert ops.get("measure") == 3
    print("\n3-Qubit Quantum Dice Circuit Diagram:")
    print(get_circuit_diagram(circuit))

    # 2. Test all 6 valid outcome mappings and both rejected outcomes (controlled)
    print("\nControlled Outcome Mapping Checks (bits_to_dice_value & roll_dice):")
    expected_map = {
        "000": 1,
        "001": 2,
        "010": 3,
        "011": 4,
        "100": 5,
        "101": 6,
        "110": None,
        "111": None,
    }
    for bits, expected in expected_map.items():
        raw = int(bits, 2)
        mapped = bits_to_dice_value(bits)
        assert mapped == expected, f"Expected {expected} for {bits}, got {mapped}"
        if expected is not None:
            with patch("modules.quantum_dice.generate_random_bits", return_value=bits):
                result = roll_dice()
                assert result == {
                    "value": expected,
                    "attempts": 1,
                    "bits": bits,
                    "raw_value": raw,
                }
            print(f"  [PASS] |{bits}> (int {raw}) -> Dice {mapped}")
        else:
            print(f"  [PASS] |{bits}> (int {raw}) -> REJECTED (None)")

    # 3. Test rejection sampling explicitly (reject 6 and 7, then accept 2 -> Dice 3)
    print("\nRejection Sampling Checks:")
    with patch(
        "modules.quantum_dice.generate_random_bits",
        side_effect=["110", "111", "010"],
    ) as mock_gen:
        result = roll_dice()
        assert result == {"value": 3, "attempts": 3, "bits": "010", "raw_value": 2}
        assert mock_gen.call_count == 3
        print(
            f"  [PASS] Sequence ['110'(6), '111'(7), '010'(2)] -> "
            f"Dice {result['value']} in {result['attempts']} attempts"
        )

    # Confirm max_attempts cap stops infinite rejection loops
    with patch(
        "modules.quantum_dice.generate_random_bits",
        side_effect=["110", "111"],
    ):
        try:
            roll_dice(max_attempts=2)
        except RuntimeError as exc:
            print(f"  [PASS] max_attempts=2 exhausted -> RuntimeError: {exc}")
        else:
            raise AssertionError("Expected RuntimeError when max_attempts is exhausted")

    # 4. Input validation and malformed output checks
    print("\nError Handling Checks:")
    invalid_cases = [
        ("max_attempts=0", ValueError, lambda: roll_dice(max_attempts=0)),
        ("max_attempts=-3", ValueError, lambda: roll_dice(max_attempts=-3)),
        ("max_attempts=True", TypeError, lambda: roll_dice(max_attempts=True)),
        ("max_attempts='5'", TypeError, lambda: roll_dice(max_attempts="5")),  # type: ignore[arg-type]
        ("bits='01' (len 2)", ValueError, lambda: bits_to_dice_value("01")),
        ("bits='012' (non-binary)", ValueError, lambda: bits_to_dice_value("012")),
        ("bits=101 (int)", TypeError, lambda: bits_to_dice_value(101)),  # type: ignore[arg-type]
    ]
    for label, expected_exc, action in invalid_cases:
        try:
            action()
        except expected_exc as exc:
            print(f"  [PASS] {label} -> {type(exc).__name__}: {exc}")
        else:
            raise AssertionError(f"Expected {expected_exc.__name__} for {label}")

    with patch("modules.quantum_dice.generate_random_bits", return_value="99"):
        try:
            roll_dice()
        except RuntimeError as exc:
            print(f"  [PASS] malformed backend bits='99' -> RuntimeError: {exc}")
        else:
            raise AssertionError("Expected RuntimeError for malformed backend output")

    # 5. Execute multiple actual quantum dice rolls
    print(f"\nRunning {NUM_ROLLS} Live Quantum Dice Rolls:")
    counts = {face: 0 for face in range(1, 7)}
    total_attempts = 0
    retries_observed = 0

    for roll_num in range(1, NUM_ROLLS + 1):
        result = roll_dice()
        value = result["value"]
        attempts = result["attempts"]
        bits = result["bits"]
        raw_value = result["raw_value"]

        assert isinstance(value, int) and 1 <= value <= 6
        assert isinstance(attempts, int) and attempts >= 1
        assert isinstance(bits, str) and len(bits) == 3
        assert isinstance(raw_value, int) and 0 <= raw_value <= 5
        assert int(bits, 2) == raw_value
        assert value == raw_value + 1

        counts[value] += 1
        total_attempts += attempts
        if attempts > 1:
            retries_observed += 1

        print(
            f"  Roll #{roll_num:02d}: Dice {value} "
            f"(accepted |{bits}> = {raw_value}, attempts={attempts})"
        )

    avg_attempts = total_attempts / NUM_ROLLS
    print("\nSummary:")
    print(f"  Total rolls: {NUM_ROLLS}")
    print(f"  Total quantum measurements: {total_attempts} (avg {avg_attempts:.2f}/roll; theoretical 1.33)")
    print(f"  Rolls that rejected at least one 6/7: {retries_observed}")
    print(f"  Outcome distribution: {counts}")
    assert sum(counts.values()) == NUM_ROLLS

    print("\nAll Module 5 tests passed successfully.")


if __name__ == "__main__":
    main()
