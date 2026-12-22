"""Quantum random binary sequence generator built on Qiskit and Qiskit Aer.

Constructs an N-qubit circuit initialized in |0...0>, applies a Hadamard (H)
gate to every qubit to produce an equal superposition over all 2^N basis
states, measures every qubit into its corresponding classical bit, and executes
a single shot on AerSimulator.

Bit ordering note (Qiskit little-endian convention):
    The returned bitstring follows Qiskit's standard measurement order:
        ``bitstring = c[n-1] c[n-2] ... c[1] c[0]``
    where the rightmost character (index -1) is the measurement of qubit 0
    (classical bit 0) and the leftmost character (index 0) is the measurement
    of qubit ``n-1`` (classical bit ``n-1``).
"""

from __future__ import annotations

from functools import lru_cache

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from modules.quantum_engine import run_simulation

_VALID_BITS = frozenset({"0", "1"})


@lru_cache(maxsize=1)
def _get_default_simulator_qubit_limit() -> int:
    """Return the maximum qubit count supported by the default AerSimulator."""
    return int(AerSimulator().num_qubits)


@lru_cache(maxsize=1)
def _get_stabilizer_qubit_limit() -> int:
    """Return the maximum qubit count supported by AerSimulator(method='stabilizer')."""
    return int(AerSimulator(method="stabilizer").num_qubits)


def _validate_number_of_bits(number_of_bits: int) -> None:
    """Validate that ``number_of_bits`` is a positive integer within simulator bounds.

    Raises:
        TypeError: If ``number_of_bits`` is not an integer (booleans rejected).
        ValueError: If ``number_of_bits`` is < 1 or exceeds the stabilizer limit.
    """
    if isinstance(number_of_bits, bool) or not isinstance(number_of_bits, int):
        raise TypeError(
            f"number_of_bits must be an integer, got {type(number_of_bits).__name__}."
        )
    if number_of_bits < 1:
        raise ValueError(
            f"number_of_bits must be a positive integer (>= 1), got {number_of_bits}."
        )

    max_qubits = _get_stabilizer_qubit_limit()
    if number_of_bits > max_qubits:
        raise ValueError(
            f"number_of_bits ({number_of_bits}) exceeds the Aer stabilizer "
            f"simulator limit ({max_qubits} qubits)."
        )


def build_random_bit_circuit(number_of_bits: int) -> QuantumCircuit:
    """Build an N-qubit Hadamard measurement circuit for random bit generation.

    Args:
        number_of_bits: Number of qubits and classical bits to allocate (>= 1).

    Returns:
        QuantumCircuit: Circuit with ``number_of_bits`` qubits and classical
            bits, a Hadamard gate on every qubit, and measurement of each qubit
            into the matching classical bit.
    """
    _validate_number_of_bits(number_of_bits)

    # Create a circuit with N qubits (all initialized to |0>) and N classical bits
    circuit = QuantumCircuit(number_of_bits, number_of_bits)

    # Apply a Hadamard gate to every qubit to place each into (|0> + |1>) / sqrt(2)
    circuit.h(range(number_of_bits))

    # Measure every qubit q[i] into classical bit c[i]
    circuit.measure(range(number_of_bits), range(number_of_bits))

    return circuit


def _run_stabilizer_simulation(circuit: QuantumCircuit) -> dict[str, int]:
    """Execute a Clifford circuit (H + measure) using Aer's stabilizer backend.

    Default ``AerSimulator()`` is bounded by RAM for statevector simulation
    (e.g., 29 qubits on this system). Because Hadamard-and-measure circuits are
    strictly Clifford, ``method='stabilizer'`` simulates them exactly in
    polynomial time and memory for large widths such as 32 or 64 qubits.
    """
    try:
        simulator = AerSimulator(method="stabilizer")
        compiled_circuit = transpile(circuit, simulator)
        job = simulator.run(compiled_circuit, shots=1)
        result = job.result()
        raw_counts = result.get_counts(compiled_circuit)
        return {str(state): int(count) for state, count in sorted(raw_counts.items())}
    except Exception as exc:
        raise RuntimeError(
            f"Stabilizer quantum circuit simulation failed: {exc}"
        ) from exc


def generate_random_bits(number_of_bits: int) -> str:
    """Generate a quantum random binary sequence of the requested length.

    Constructs a single ``number_of_bits``-qubit Hadamard circuit, executes one
    measurement shot on Qiskit Aer, and returns the resulting bitstring.

    Args:
        number_of_bits: Number of random bits to generate (positive integer).

    Returns:
        str: Binary string of length ``number_of_bits`` containing only ``'0'``
            and ``'1'`` characters in Qiskit's little-endian bit order
            (``c[n-1]...c[1]c[0]``). Leading zeros are preserved.

    Raises:
        TypeError: If ``number_of_bits`` is not an integer (booleans rejected).
        ValueError: If ``number_of_bits`` is < 1 or exceeds the simulator limit.
        RuntimeError: If simulation fails or returns malformed measurement counts.
    """
    circuit = build_random_bit_circuit(number_of_bits)

    # Reuse quantum_engine.run_simulation() whenever the circuit fits within the
    # default AerSimulator qubit limit; switch to Aer's exact stabilizer method
    # for wider Clifford circuits (e.g., 32 and 64 bits).
    if number_of_bits <= _get_default_simulator_qubit_limit():
        counts = run_simulation(shots=1, circuit=circuit)
    else:
        counts = _run_stabilizer_simulation(circuit)

    if not isinstance(counts, dict) or len(counts) != 1:
        raise RuntimeError(
            f"Expected exactly 1 measurement outcome for shots=1, got {counts!r}."
        )

    bitstring, count = next(iter(counts.items()))
    if count != 1:
        raise RuntimeError(
            f"Expected measurement count of 1 for shots=1, got {counts!r}."
        )
    if not isinstance(bitstring, str) or len(bitstring) != number_of_bits:
        raise RuntimeError(
            f"Expected bitstring of length {number_of_bits}, got {bitstring!r}."
        )
    if not set(bitstring).issubset(_VALID_BITS):
        raise RuntimeError(
            f"Measurement result contains non-binary characters: {bitstring!r}."
        )

    return bitstring
