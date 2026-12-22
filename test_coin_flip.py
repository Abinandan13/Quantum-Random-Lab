"""Standalone test script for modules/coin_flip.py."""

from unittest.mock import patch

from modules.coin_flip import OUTCOME_MAP, flip_coin, map_measurement_to_outcome

NUM_FLIPS = 12


def main() -> None:
    print("=== Quantum Coin Flip Test ===")

    # 1. Verify exact mapping for both possible measurement outcomes
    print("\nOutcome Mapping Checks:")
    assert map_measurement_to_outcome("0") == "HEADS"
    assert map_measurement_to_outcome("1") == "TAILS"
    print("  [PASS] '0' -> HEADS")
    print("  [PASS] '1' -> TAILS")

    # 2. Verify error handling on invalid mapping inputs
    print("\nError Handling Checks:")
    invalid_mapping_cases = [
        ("bit='2'", ValueError, lambda: map_measurement_to_outcome("2")),
        ("bit=''", ValueError, lambda: map_measurement_to_outcome("")),
        ("bit=0 (int)", TypeError, lambda: map_measurement_to_outcome(0)),  # type: ignore[arg-type]
    ]
    for label, expected_exc, action in invalid_mapping_cases:
        try:
            action()
        except expected_exc as exc:
            print(f"  [PASS] {label} -> {type(exc).__name__}: {exc}")
        else:
            raise AssertionError(f"Expected {expected_exc.__name__} for {label}")

    # Verify flip_coin handles unexpected simulator payloads cleanly
    bad_payloads = [
        ("empty counts", {}),
        ("multiple outcomes", {"0": 1, "1": 1}),
        ("wrong shot count", {"0": 2}),
        ("invalid bit key", {"2": 1}),
    ]
    for label, payload in bad_payloads:
        with patch("modules.coin_flip.run_simulation", return_value=payload):
            try:
                flip_coin()
            except RuntimeError as exc:
                print(f"  [PASS] {label} -> RuntimeError: {exc}")
            else:
                raise AssertionError(f"Expected RuntimeError for {label}")

    # 3. Execute multiple real individual quantum coin flips (shots=1 each)
    print(f"\nRunning {NUM_FLIPS} Individual Quantum Coin Flips (shots=1 each):")
    tallies = {"HEADS": 0, "TAILS": 0}
    observed_bits = set()

    for flip_num in range(1, NUM_FLIPS + 1):
        result = flip_coin()
        assert isinstance(result, dict)
        assert set(result.keys()) == {"bit", "outcome"}

        bit = result["bit"]
        outcome = result["outcome"]
        assert bit in OUTCOME_MAP, f"Unexpected measured bit: {bit!r}"
        assert outcome == OUTCOME_MAP[bit], f"Mismatch: bit={bit!r}, outcome={outcome!r}"

        observed_bits.add(bit)
        tallies[outcome] += 1
        print(f"  Flip #{flip_num:02d}: measurement=|{bit}> -> {outcome}")

    print("\nSummary:")
    print(f"  Total flips: {NUM_FLIPS}")
    print(f"  HEADS (|0>): {tallies['HEADS']}")
    print(f"  TAILS (|1>): {tallies['TAILS']}")
    print(f"  Observed bits in live run: {sorted(observed_bits)}")
    assert sum(tallies.values()) == NUM_FLIPS

    print("\nAll Module 3 tests passed successfully.")


if __name__ == "__main__":
    main()
