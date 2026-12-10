"""Проверки машинного кода по эталонным байтам и запуску CLI."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembler import parse_program
from src.encoder import encode_instruction, encode_program, format_bytes
from src.isa import COMMAND_SIZE

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples" / "spec.asm"
EXPECTED = tuple(bytes.fromhex(item) for item in (
    "B0 FE 00 00 00 90 01 00 00 00 00 00 00 00",
    "54 41 17 00 00 C0 03 00 00 00 00 00 00 00",
    "CD 3E 00 00 00 9D 01 00 00 00 00 00 00 00",
    "11 EF 25 00 00 20 58 00 00 20 69 00 00 00",
))


def run_assembler(output: Path, *flags: str) -> subprocess.CompletedProcess:
    """Запустить ассемблер в отдельном процессе Python."""
    return subprocess.run(
        [sys.executable, "-m", "src.assembler", str(SOURCE),
         str(output), *flags],
        cwd=ROOT, capture_output=True, encoding="utf-8", check=True,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


class EncoderTests(unittest.TestCase):
    """Проверить эталонные байты, размер и режимы запуска."""

    def test_instruction_bytes(self):
        """Сравнить каждую команду с последовательностью из методички."""
        program = parse_program(SOURCE.read_text(encoding="utf-8"))
        for instruction, expected in zip(program, EXPECTED, strict=True):
            with self.subTest(instruction=instruction):
                actual = encode_instruction(instruction)
                self.assertEqual(actual, expected)
                self.assertEqual(len(actual), COMMAND_SIZE)

    def test_program_bytes(self):
        """Сравнить машинный код всей программы с эталоном."""
        program = parse_program(SOURCE.read_text(encoding="utf-8"))
        self.assertEqual(encode_program(program), b"".join(EXPECTED))

    def test_binary_cli(self):
        """Проверить запись файла, размер и вывод тестового режима."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out" / "spec.bin"
            result = run_assembler(output, "--test")
            self.assertEqual(output.read_bytes(), b"".join(EXPECTED))
            lines = [format_bytes(item) for item in EXPECTED]
            size = len(EXPECTED) * COMMAND_SIZE
            lines.append(f"Размер двоичного файла: {size} байт")
            self.assertEqual(result.stdout.splitlines(), lines)

    def test_ir_cli(self):
        """Проверить сохранение режима первого этапа без записи файла."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "spec.bin"
            result = run_assembler(output, "--ir")
            self.assertFalse(output.exists())
            self.assertIn("A=48, B=509, C=800", result.stdout)

    def test_default_cli(self):
        """Проверить обычный режим без вывода байтов."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "spec.bin"
            result = run_assembler(output)
            self.assertEqual(output.read_bytes(), b"".join(EXPECTED))
            size = len(EXPECTED) * COMMAND_SIZE
            self.assertEqual(result.stdout.strip(),
                             f"Размер двоичного файла: {size} байт")
