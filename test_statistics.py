"""Standalone test script for modules/statistics.py and modules/visualization.py.

Uses controlled test data so every statistic, percentage, and error check is
exact and reproducible. Generates sample charts inside assets/.
"""

import math
import tempfile
from pathlib import Path

from modules.statistics import (
    calculate_bit_stats,
    calculate_coin_flip_stats,
    calculate_dice_stats,
)
from modules.visualization import (
    DEFAULT_BITS_CHART,
    DEFAULT_COIN_CHART,
    DEFAULT_DICE_CHART,
    plot_coin_flip_chart,
    plot_dice_chart,
    plot_random_bits_chart,
)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def assert_raises(label: str, expected_exc: type[BaseException], action) -> None:
    try:
        action()
    except expected_exc as exc:
        print(f"  [PASS] {label} -> {type(exc).__name__}: {exc}")
    else:
        raise AssertionError(f"Expected {expected_exc.__name__} for {label}")


def assert_valid_png(path: Path) -> None:
    assert path.exists(), f"Chart file does not exist: {path}"
    assert path.is_file(), f"Chart path is not a file: {path}"
    size = path.stat().st_size
    assert size > 0, f"Chart file is empty: {path}"
    header = path.read_bytes()[:8]
    assert header == PNG_SIGNATURE, f"Invalid PNG signature in {path}: {header!r}"
    print(f"  [PASS] Saved PNG: {path.name} ({size:,} bytes)")


def main() -> None:
    print("=== Statistics & Visualization Test ===")

    # 1. Coin Flip Statistics (controlled data)
    print("\n1. Coin Flip Statistics Checks:")
    coin_data = ["HEADS", "TAILS", "HEADS", "HEADS", "TAILS", "HEADS", "HEADS", "TAILS"]
    coin_stats = calculate_coin_flip_stats(coin_data)
    assert coin_stats["total_flips"] == 8
    assert coin_stats["heads_count"] == 5
    assert coin_stats["tails_count"] == 3
    assert math.isclose(coin_stats["heads_percentage"], 62.5)
    assert math.isclose(coin_stats["tails_percentage"], 37.5)
    assert math.isclose(coin_stats["heads_percentage"] + coin_stats["tails_percentage"], 100.0)
    print(f"  [PASS] Controlled list -> {coin_stats}")

    coin_dicts = [
        {"bit": "0", "outcome": "HEADS"},
        {"bit": "1", "outcome": "TAILS"},
        {"bit": "0", "outcome": "HEADS"},
        {"bit": "1", "outcome": "TAILS"},
    ]
    coin_dict_stats = calculate_coin_flip_stats(coin_dicts)
    assert coin_dict_stats["total_flips"] == 4
    assert coin_dict_stats["heads_count"] == 2
    assert coin_dict_stats["tails_count"] == 2
    assert math.isclose(coin_dict_stats["heads_percentage"], 50.0)
    assert math.isclose(coin_dict_stats["tails_percentage"], 50.0)
    print(f"  [PASS] flip_coin() dicts -> {coin_dict_stats}")

    empty_coin = calculate_coin_flip_stats([])
    assert empty_coin == {
        "total_flips": 0,
        "heads_count": 0,
        "tails_count": 0,
        "heads_percentage": 0.0,
        "tails_percentage": 0.0,
    }
    print(f"  [PASS] Empty coin input -> {empty_coin}")

    # 2. Random Bit Statistics (controlled data)
    print("\n2. Random Bit Statistics Checks:")
    bit_data = "0010110010100010"  # 16 bits: 10 zeros, 6 ones
    bit_stats = calculate_bit_stats(bit_data)
    assert bit_stats["total_bits"] == 16
    assert bit_stats["zeros_count"] == 10
    assert bit_stats["ones_count"] == 6
    assert math.isclose(bit_stats["zeros_percentage"], 62.5)
    assert math.isclose(bit_stats["ones_percentage"], 37.5)
    assert math.isclose(bit_stats["zeros_percentage"] + bit_stats["ones_percentage"], 100.0)
    print(f"  [PASS] Controlled bits ({bit_data}) -> {bit_stats}")

    all_zeros = calculate_bit_stats("0000")
    assert all_zeros["zeros_percentage"] == 100.0
    assert all_zeros["ones_percentage"] == 0.0
    print(f"  [PASS] All zeros -> {all_zeros}")

    empty_bits = calculate_bit_stats("")
    assert empty_bits == {
        "total_bits": 0,
        "zeros_count": 0,
        "ones_count": 0,
        "zeros_percentage": 0.0,
        "ones_percentage": 0.0,
    }
    print(f"  [PASS] Empty bit string -> {empty_bits}")

    # 3. Dice Statistics (controlled data)
    print("\n3. Dice Statistics Checks:")
    dice_data = [1, 2, 2, 3, 4, 4, 4, 5, 6, 6]  # sum=37, n=10, avg=3.7, mode=[4]
    dice_stats = calculate_dice_stats(dice_data)
    assert dice_stats["total_rolls"] == 10
    assert dice_stats["frequencies"] == {1: 1, 2: 2, 3: 1, 4: 3, 5: 1, 6: 2}
    assert math.isclose(dice_stats["percentages"][1], 10.0)
    assert math.isclose(dice_stats["percentages"][2], 20.0)
    assert math.isclose(dice_stats["percentages"][3], 10.0)
    assert math.isclose(dice_stats["percentages"][4], 30.0)
    assert math.isclose(dice_stats["percentages"][5], 10.0)
    assert math.isclose(dice_stats["percentages"][6], 20.0)
    assert math.isclose(sum(dice_stats["percentages"].values()), 100.0)
    assert math.isclose(dice_stats["average"], 3.7)
    assert dice_stats["most_frequent"] == [4]
    print(f"  [PASS] Controlled rolls -> {dice_stats}")

    tie_stats = calculate_dice_stats([1, 1, 6, 6])
    assert math.isclose(tie_stats["average"], 3.5)
    assert tie_stats["most_frequent"] == [1, 6]
    print(f"  [PASS] Tie case [1, 1, 6, 6] -> avg={tie_stats['average']}, mode={tie_stats['most_frequent']}")

    dice_dicts = [
        {"value": 3, "attempts": 1, "bits": "010", "raw_value": 2},
        {"value": 5, "attempts": 2, "bits": "100", "raw_value": 4},
        {"value": 5, "attempts": 1, "bits": "100", "raw_value": 4},
    ]
    dice_dict_stats = calculate_dice_stats(dice_dicts)
    assert dice_dict_stats["total_rolls"] == 3
    assert math.isclose(dice_dict_stats["average"], 13 / 3)
    assert dice_dict_stats["most_frequent"] == [5]
    print(f"  [PASS] roll_dice() dicts -> avg={dice_dict_stats['average']:.4f}, mode={dice_dict_stats['most_frequent']}")

    empty_dice = calculate_dice_stats([])
    assert empty_dice == {
        "total_rolls": 0,
        "frequencies": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0},
        "percentages": {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0},
        "average": 0.0,
        "most_frequent": [],
    }
    print(f"  [PASS] Empty dice input -> {empty_dice}")

    # 4. Invalid Input Checks
    print("\n4. Invalid Input Checks:")
    # Coin
    assert_raises("coin raw str 'HEADS'", TypeError, lambda: calculate_coin_flip_stats("HEADS"))  # type: ignore[arg-type]
    assert_raises("coin int 123", TypeError, lambda: calculate_coin_flip_stats(123))  # type: ignore[arg-type]
    assert_raises("coin invalid outcome", ValueError, lambda: calculate_coin_flip_stats(["EDGE"]))
    assert_raises("coin dict missing outcome", ValueError, lambda: calculate_coin_flip_stats([{"bit": "0"}]))
    assert_raises("coin non-str element", TypeError, lambda: calculate_coin_flip_stats([1]))  # type: ignore[list-item]
    # Bits
    assert_raises("bits int 1010", TypeError, lambda: calculate_bit_stats(1010))  # type: ignore[arg-type]
    assert_raises("bits None", TypeError, lambda: calculate_bit_stats(None))  # type: ignore[arg-type]
    assert_raises("bits list ['0','1']", TypeError, lambda: calculate_bit_stats(["0", "1"]))  # type: ignore[arg-type]
    assert_raises("bits invalid char '0102'", ValueError, lambda: calculate_bit_stats("0102"))
    assert_raises("bits alpha 'abc'", ValueError, lambda: calculate_bit_stats("abc"))
    # Dice
    assert_raises("dice raw str '123'", TypeError, lambda: calculate_dice_stats("123"))  # type: ignore[arg-type]
    assert_raises("dice int 5", TypeError, lambda: calculate_dice_stats(5))  # type: ignore[arg-type]
    assert_raises("dice value 0", ValueError, lambda: calculate_dice_stats([0]))
    assert_raises("dice value 7", ValueError, lambda: calculate_dice_stats([7]))
    assert_raises("dice negative -1", ValueError, lambda: calculate_dice_stats([-1]))
    assert_raises("dice bool True", TypeError, lambda: calculate_dice_stats([True]))
    assert_raises("dice str element '3'", TypeError, lambda: calculate_dice_stats(["3"]))  # type: ignore[list-item]
    assert_raises("dice dict missing value", ValueError, lambda: calculate_dice_stats([{"attempts": 1}]))

    # 5. Chart Generation & File Creation Checks (saved into assets/)
    print("\n5. Chart Generation Checks (assets/):")
    coin_path = plot_coin_flip_chart(coin_data)
    bits_path = plot_random_bits_chart(bit_data)
    dice_path = plot_dice_chart(dice_data)

    assert coin_path == DEFAULT_COIN_CHART
    assert bits_path == DEFAULT_BITS_CHART
    assert dice_path == DEFAULT_DICE_CHART

    assert_valid_png(coin_path)
    assert_valid_png(bits_path)
    assert_valid_png(dice_path)

    # Confirm empty-input charts also render cleanly without error
    print("\n6. Empty-Input Chart Generation Checks (temp dir):")
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        assert_valid_png(plot_coin_flip_chart([], tmp / "empty_coin.png"))
        assert_valid_png(plot_random_bits_chart("", tmp / "empty_bits.png"))
        assert_valid_png(plot_dice_chart([], tmp / "empty_dice.png"))

    print("\nAll Module 6 tests passed successfully.")


if __name__ == "__main__":
    main()
