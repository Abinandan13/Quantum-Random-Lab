"""Standalone test script for modules/quantum_engine.py."""

import sys

from qiskit import QuantumCircuit

from modules.quantum_engine import (
    DEFAULT_SHOTS,
    build_quantum_circuit,
    get_circuit_diagram,
    run_simulation,
)


def main() -> None:
    # Ensure Unicode circuit box-drawing characters print cleanly on Windows consoles
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=== Quantum Circuit Engine Test ===")

    # 1. Build circuit and verify structure
    circuit = build_quantum_circuit()
    assert circuit.num_qubits == 1, f"Expected 1 qubit, got {circuit.num_qubits}"
    assert circuit.num_clbits == 1, f"Expected 1 classical bit, got {circuit.num_clbits}"
    ops = circuit.count_ops()
    assert ops.get("h") == 1, f"Expected 1 Hadamard gate, got ops={ops}"
    assert ops.get("measure") == 1, f"Expected 1 measurement, got ops={ops}"
    print(f"\nCircuit qubits: {circuit.num_qubits}, classical bits: {circuit.num_clbits}")
    print(f"Circuit operations: {dict(ops)}")

    # 2. Display quantum circuit diagram
    print("\nQuantum Circuit Diagram:")
    print(get_circuit_diagram(circuit))

    # 3. Run simulation with default shots (1000)
    counts = run_simulation(shots=DEFAULT_SHOTS, circuit=circuit)
    total = sum(counts.values())
    assert total == DEFAULT_SHOTS, f"Expected {DEFAULT_SHOTS} total counts, got {total}"
    assert set(counts.keys()).issubset({"0", "1"}), f"Unexpected states: {counts}"
    print(f"\nMeasurement Counts ({DEFAULT_SHOTS} shots): {counts}")
    for state, count in counts.items():
        pct = (count / total) * 100
        print(f"  |{state}>: {count} ({pct:.1f}%)")

    # 4. Run single-shot coin flip (default circuit created internally)
    single_counts = run_simulation(shots=1)
    assert sum(single_counts.values()) == 1
    print(f"\nSingle-Shot Test (1 shot): {single_counts}")

    # 5. Verify error handling
    invalid_cases = [
        ("shots=0", ValueError, lambda: run_simulation(shots=0)),
        ("shots=-10", ValueError, lambda: run_simulation(shots=-10)),
        ("shots='100'", TypeError, lambda: run_simulation(shots="100")),  # type: ignore[arg-type]
        ("shots=True", TypeError, lambda: run_simulation(shots=True)),
        ("circuit='bad'", TypeError, lambda: run_simulation(shots=10, circuit="bad")),  # type: ignore[arg-type]
        ("no clbits", ValueError, lambda: run_simulation(shots=10, circuit=QuantumCircuit(1))),
    ]

    print("\nError Handling Checks:")
    for label, expected_exc, action in invalid_cases:
        try:
            action()
        except expected_exc as exc:
            print(f"  [PASS] {label} -> {type(exc).__name__}: {exc}")
        else:
            raise AssertionError(f"Expected {expected_exc.__name__} for {label}")

    print("\nAll Module 2 tests passed successfully.")


if __name__ == "__main__":
    main()
