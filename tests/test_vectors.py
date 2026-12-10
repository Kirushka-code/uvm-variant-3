"""Проверки поэлементного сложения двух векторов длины пять."""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIRST = 300
LAST = 309
VECTOR_LENGTH = 5
CASES = (
    ((1, 2, 3, 4, 5), (11, 22, 33, 44, 55)),
    ((0, 5, 0, 9, 0), (7, 5, 0, 10, 8)),
    ((67108863, 60000000, 12345678, 1, 0),
     (67108864, 120000000, 21111110, 67108864, 67108863)),
)


def run_example(number: int, folder: Path) -> list[tuple[int, int]]:
    """Ассемблировать пример, выполнить его и прочитать CSV-дамп."""
    source = ROOT / "examples" / f"vector_{number}.asm"
    binary = folder / "vector.bin"
    dump = folder / "vector.csv"
    subprocess.run(
        [sys.executable, "-m", "src.assembler", str(source), str(binary)],
        cwd=ROOT, check=True, capture_output=True,
    )
    subprocess.run(
        [sys.executable, "-m", "src.interpreter", str(binary), str(dump),
         str(FIRST), str(LAST)], cwd=ROOT, check=True, capture_output=True,
    )
    with dump.open(encoding="utf-8", newline="") as stream:
        return [(int(row["address"]), int(row["value"]))
                for row in csv.DictReader(stream)]


class VectorTests(unittest.TestCase):
    """Сравнить дампы всех примеров с независимыми эталонами."""

    def check_example(self, number: int) -> None:
        """Проверить адреса, неизменность первого вектора и суммы."""
        first, expected = CASES[number - 1]
        with tempfile.TemporaryDirectory() as directory:
            rows = run_example(number, Path(directory))
        self.assertEqual([address for address, _ in rows],
                         list(range(FIRST, LAST + 1)))
        values = tuple(value for _, value in rows)
        self.assertEqual(values[:VECTOR_LENGTH], first)
        self.assertEqual(values[VECTOR_LENGTH:], expected)

    def test_positive(self):
        """Проверить сложение положительных элементов."""
        self.check_example(1)

    def test_zero(self):
        """Проверить сложение векторов с нулевыми элементами."""
        self.check_example(2)

    def test_large(self):
        """Проверить сложение больших целых чисел."""
        self.check_example(3)
