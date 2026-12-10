"""Проверки декодирования, памяти, копирования массива и CSV-дампа."""

import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembler import parse_program
from src.decoder import decode_instruction
from src.encoder import encode_program
from src.interpreter import run_program
from src.isa import COMMAND_SIZE
from src.memory import MAX_ADDRESS, Memory, dump_memory

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
COPY_START = 100
COPY_END = 109
COPY_VALUES = [12, 34, 56, 78, 90]


def assemble_example(name: str) -> bytes:
    """Получить машинный код примера из текстового файла."""
    source = (EXAMPLES / name).read_text(encoding="utf-8")
    return encode_program(parse_program(source))


class DecoderTests(unittest.TestCase):
    """Проверить извлечение полей команд и обнаружение ошибок."""

    def test_specification(self):
        """Сравнить декодированные поля с эталонной спецификацией."""
        data = bytes.fromhex(
            "B0 FE 00 00 00 90 01 00 00 00 00 00 00 00 "
            "54 41 17 00 00 C0 03 00 00 00 00 00 00 00 "
            "CD 3E 00 00 00 9D 01 00 00 00 00 00 00 00 "
            "11 EF 25 00 00 20 58 00 00 20 69 00 00 00"
        )
        expected = [(48, 509, 800), (84, 2, 186, 30),
                    (77, 125, 826), (17, 30, 303, 705, 841)]
        actual = [decode_instruction(data[i:i + COMMAND_SIZE])
                  for i in range(0, len(data), COMMAND_SIZE)]
        self.assertEqual(actual, expected)

    def test_invalid_code(self):
        """Отклонить неизвестную команду и ненулевые резервные биты."""
        invalid = [bytes(COMMAND_SIZE), b"\x30" + b"\xff" * 13]
        for data in invalid:
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    decode_instruction(data)

    def test_truncated_program(self):
        """Отклонить программу с неполной последней командой."""
        with self.assertRaises(ValueError):
            run_program(assemble_example("copy.asm")[:-1])


class MemoryTests(unittest.TestCase):
    """Проверить модель адресного пространства и диапазон дампа."""

    def test_default_and_boundary(self):
        """Проверить нулевую инициализацию и крайний допустимый адрес."""
        memory = Memory()
        self.assertEqual(memory.read(MAX_ADDRESS), 0)
        memory.write(MAX_ADDRESS, 42)
        self.assertEqual(memory.read(MAX_ADDRESS), 42)

    def test_invalid_address(self):
        """Отклонить адреса за пределами 32-битного пространства."""
        memory = Memory()
        for address in (-1, MAX_ADDRESS + 1):
            with self.assertRaises(ValueError):
                memory.read(address)
            with self.assertRaises(ValueError):
                memory.write(address, 42)

    def test_dump_range(self):
        """Проверить включительные границы и нулевые ячейки CSV."""
        memory = Memory()
        memory.write(11, 42)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "dump.csv"
            dump_memory(memory, output, 10, 12)
            with output.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.reader(stream))
            self.assertEqual(rows, [["address", "value"], ["10", "0"],
                                    ["11", "42"], ["12", "0"]])
            with self.assertRaises(ValueError):
                dump_memory(memory, output, 12, 10)


class InterpreterTests(unittest.TestCase):
    """Проверить команды УВМ и выполнение тестового примера."""

    def test_memory_operations(self):
        """Проверить загрузку, чтение со смещением и косвенную запись."""
        source = ("load 0, 100\nload 103, 42\nread 3, 0, 2\n"
                  "load 1, 200\nwrite 2, 1\n")
        memory = run_program(encode_program(parse_program(source)))
        self.assertEqual(memory.read(2), 42)
        self.assertEqual(memory.read(200), 42)
        self.assertEqual(memory.read(0), 100)

    def test_separate_memory(self):
        """Убедиться, что запись в данные не изменяет память команд."""
        source = "load 0, 77\nload 14, 88\nload 28, 99\n"
        program = encode_program(parse_program(source))
        memory = run_program(program)
        self.assertEqual(memory.read(0), 77)
        self.assertEqual(memory.read(14), 88)
        self.assertEqual(memory.read(28), 99)
        self.assertEqual(program, encode_program(parse_program(source)))

    def test_copy(self):
        """Сравнить исходный массив и его копию с эталоном."""
        memory = run_program(assemble_example("copy.asm"))
        values = [memory.read(i) for i in range(COPY_START, COPY_END + 1)]
        self.assertEqual(values, COPY_VALUES * 2)

    def test_cli(self):
        """Проверить чтение бинарного файла и запись результата в CSV."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy.bin"
            output = Path(directory) / "out" / "copy.csv"
            binary.write_bytes(assemble_example("copy.asm"))
            args = [sys.executable, "-m", "src.interpreter", str(binary),
                    str(output), str(COPY_START), str(COPY_END)]
            subprocess.run(args, cwd=ROOT, check=True, capture_output=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            with output.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([int(row["value"]) for row in rows],
                             COPY_VALUES * 2)
            self.assertEqual([int(row["address"]) for row in rows],
                             list(range(COPY_START, COPY_END + 1)))
