"""Проверки сложения, адресации операндов и сохранения результата."""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembler import parse_program
from src.encoder import encode_program
from src.interpreter import run_program
from src.isa import CONSTANT_BITS, mask

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "add.asm"
START = 200
END = 205
EXPECTED = [25, 99, 17, 42, 0, 25]


def run_source(source: str):
    """Ассемблировать текст и выполнить полученные машинные команды."""
    return run_program(encode_program(parse_program(source)))


class AluTests(unittest.TestCase):
    """Проверить операцию сложения на разных режимах адресации."""

    def test_example(self):
        """Проверить результаты сложения и сохранность операндов."""
        memory = run_source(EXAMPLE.read_text(encoding="utf-8"))
        values = [memory.read(i) for i in range(START, END + 1)]
        self.assertEqual(values, EXPECTED)

    def test_in_place(self):
        """Проверить запись суммы в ячейку второго операнда."""
        source = "load 0, 100\nload 20, 7\nload 100, 8\nadd 0, 20, 0, 100"
        memory = run_source(source)
        self.assertEqual(memory.read(100), 15)
        self.assertEqual(memory.read(20), 7)

    def test_large_sum(self):
        """Проверить сумму, превышающую разрядность поля константы."""
        value = mask(CONSTANT_BITS)
        source = (f"load 0, 100\nload 20, {value}\n"
                  f"load 100, {value}\nadd 0, 20, 0, 101")
        self.assertEqual(run_source(source).read(101), value * 2)

    def test_csv_cli(self):
        """Проверить полный цикл ассемблирования и формирования CSV."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "add.bin"
            output = Path(directory) / "add.csv"
            subprocess.run(
                [sys.executable, "-m", "src.assembler", str(EXAMPLE),
                 str(binary)], cwd=ROOT, check=True, capture_output=True,
            )
            subprocess.run(
                [sys.executable, "-m", "src.interpreter", str(binary),
                 str(output), str(START), str(END)],
                cwd=ROOT, check=True, capture_output=True,
            )
            with output.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([int(row["value"]) for row in rows], EXPECTED)
            self.assertEqual([int(row["address"]) for row in rows],
                             list(range(START, END + 1)))
