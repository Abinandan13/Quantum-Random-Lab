"""Core quantum circuit engine for the Quantum Coin Flip & Random Number Generator.

Provides reusable functions to construct a single-qubit Hadamard circuit and
execute it on Qiskit Aer's local simulator.
"""

from __future__ import annotations

from typing import Dict, Optional

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

DEFAULT_SHOTS = 1000


def build_quantum_circuit() -> QuantumCircuit:
    """Build a single-qubit superposition circuit for a quantum coin flip.

    The circuit allocates 1 qubit (initialized by Qiskit to |0>) and 1 classical
    bit, applies a Hadamard (H) gate to place the qubit into an equal
    superposition (|0> + |1>) / sqrt(2), and measures the qubit into the
    classical bit.

    Returns:
        QuantumCircuit: Configured 1-qubit, 1-classical-bit circuit.
    """
    # Create a circuit with 1 qubit (starts in |0>) and 1 classical bit
    circuit = QuantumCircuit(1, 1)

    # Apply the Hadamard gate to create an equal superposition of |0> and |1>
    circuit.h(0)

    # Measure qubit 0 and store the collapsed result in classical bit 0
    circuit.measure(0, 0)

    return circuit


def run_simulation(
    shots: int = DEFAULT_SHOTS,
    circuit: Optional[QuantumCircuit] = None,
) -> Dict[str, int]:
    """Execute a quantum circuit on the local AerSimulator and return counts.

    Args:
        shots: Number of times to execute and measure the circuit (must be >= 1).
        circuit: Optional QuantumCircuit to execute. If omitted, the default
            single-qubit Hadamard coin-flip circuit is built automatically.

    Returns:
        Dict[str, int]: Mapping of measured bitstrings (e.g., '0', '1') to their
            observed occurrence counts, sorted by bitstring key.

    Raises:
        TypeError: If ``shots`` is not an integer or ``circuit`` is not a
            ``QuantumCircuit``.
        ValueError: If ``shots`` is less than 1 or ``circuit`` contains no
            classical bits for measurement storage.
        RuntimeError: If transpilation or simulation execution fails.
    """
    # Reject bool explicitly because bool is a subclass of int in Python
    if isinstance(shots, bool) or not isinstance(shots, int):
        raise TypeError(f"shots must be an integer, got {type(shots).__name__}.")
    if shots < 1:
        raise ValueError(f"shots must be a positive integer (>= 1), got {shots}.")

    if circuit is None:
        target_circuit = build_quantum_circuit()
    else:
        if not isinstance(circuit, QuantumCircuit):
            raise TypeError(
                f"circuit must be a QuantumCircuit instance, got {type(circuit).__name__}."
            )
        if circuit.num_clbits < 1:
            raise ValueError(
                "circuit must have at least one classical bit to store measurement results."
            )
        target_circuit = circuit

    try:
        # Initialize the local Qiskit Aer simulator backend
        simulator = AerSimulator()

        # Transpile the circuit into gate operations supported by AerSimulator
        compiled_circuit = transpile(target_circuit, simulator)

        # Execute the circuit for the requested number of shots
        job = simulator.run(compiled_circuit, shots=shots)
        result = job.result()

        # Retrieve raw measurement counts and normalize to plain sorted dict[str, int]
        raw_counts = result.get_counts(compiled_circuit)
        counts: Dict[str, int] = {
            str(state): int(count) for state, count in sorted(raw_counts.items())
        }
        return counts
    except Exception as exc:
        raise RuntimeError(f"Quantum circuit simulation failed: {exc}") from exc


def get_circuit_diagram(circuit: Optional[QuantumCircuit] = None) -> str:
    """Return a plain-text ASCII/Unicode diagram of the given quantum circuit.

    Args:
        circuit: Optional QuantumCircuit to draw. If omitted, uses the default
            single-qubit Hadamard coin-flip circuit.

    Returns:
        str: Text representation of the circuit diagram.

    Raises:
        TypeError: If ``circuit`` is provided and is not a ``QuantumCircuit``.
    """
    if circuit is None:
        target_circuit = build_quantum_circuit()
    elif not isinstance(circuit, QuantumCircuit):
        raise TypeError(
            f"circuit must be a QuantumCircuit instance, got {type(circuit).__name__}."
        )
    else:
        target_circuit = circuit

    return str(target_circuit.draw(output="text"))
