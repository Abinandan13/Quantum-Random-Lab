"""Standalone test script for modules/random_bit_generator.py."""

import sys
from unittest.mock import patch

from modules.quantum_engine import get_circuit_diagram
from modules.random_bit_generator import (
    _get_default_simulator_qubit_limit,
    _get_stabilizer_qubit_limit,
    build_random_bit_circuit,
    generate_random_bits,
)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=== Quantum Random Bit Generator Test ===")
    print(f"Default AerSimulator qubit limit: {_get_default_simulator_qubit_limit()}")
    print(f"Stabilizer AerSimulator qubit limit: {_get_stabilizer_qubit_limit()}")

    # 1. Verify circuit construction on a 4-qubit example and display diagram
    sample_circuit = build_random_bit_circuit(4)
    assert sample_circuit.num_qubits == 4
    assert sample_circuit.num_clbits == 4
    ops = sample_circuit.count_ops()
    assert ops.get("h") == 4
    assert ops.get("measure") == 4
    print("\nSample 4-Qubit Random Bit Circuit Diagram:")
    print(get_circuit_diagram(sample_circuit))

    # 2. Test multiple sequence lengths (including default and stabilizer paths)
    print("\nGenerated Quantum Random Bit Sequences:")
    test_lengths = [1, 8, 16, 32, 64]
    for length in test_lengths:
        bits = generate_random_bits(length)
        assert isinstance(bits, str), f"Expected str, got {type(bits).__name__}"
        assert len(bits) == length, f"Expected length {length}, got {len(bits)}"
        assert set(bits).issubset({"0", "1"}), f"Invalid binary chars in {bits!r}"
        ones = bits.count("1")
        zeros = bits.count("0")
        print(f"  {length:2d} bits -> {bits}  (0s={zeros}, 1s={ones})")

    # 3. Run multiple 8-bit sequences to confirm repeated calls work cleanly
    print("\nRepeated 8-Bit Generation (3 runs):")
    runs = [generate_random_bits(8) for _ in range(3)]
    for idx, bits in enumerate(runs, start=1):
        assert len(bits) == 8 and set(bits).issubset({"0", "1"})
        print(f"  Run #{idx}: {bits}")

    # 4. Verify invalid input error handling
    print("\nInvalid Input Checks:")
    max_qubits = _get_stabilizer_qubit_limit()
    invalid_cases = [
        ("0", ValueError, lambda: generate_random_bits(0)),
        ("-8", ValueError, lambda: generate_random_bits(-8)),
        ("8.5 (float)", TypeError, lambda: generate_random_bits(8.5)),  # type: ignore[arg-type]
        ("'8' (str)", TypeError, lambda: generate_random_bits("8")),  # type: ignore[arg-type]
        ("True (bool)", TypeError, lambda: generate_random_bits(True)),
        ("None", TypeError, lambda: generate_random_bits(None)),  # type: ignore[arg-type]
        (f"{max_qubits + 1} (> limit)", ValueError, lambda: generate_random_bits(max_qubits + 1)),
    ]
    for label, expected_exc, action in invalid_cases:
        try:
            action()
        except expected_exc as exc:
            print(f"  [PASS] {label} -> {type(exc).__name__}: {exc}")
        else:
            raise AssertionError(f"Expected {expected_exc.__name__} for {label}")

    # 5. Verify malformed simulator output handling
    print("\nMalformed Simulator Output Checks:")
    bad_payloads = [
        ("empty counts", {}),
        ("wrong length", {"0101": 1}),
        ("non-binary chars", {"01010102": 1}),
        ("wrong shot count", {"01010101": 2}),
    ]
    for label, payload in bad_payloads:
        with patch("modules.random_bit_generator.run_simulation", return_value=payload):
            try:
                generate_random_bits(8)
            except RuntimeError as exc:
                print(f"  [PASS] {label} -> RuntimeError: {exc}")
            else:
                raise AssertionError(f"Expected RuntimeError for {label}")

    print("\nAll Module 4 tests passed successfully.")


if __name__ == "__main__":
    main()
