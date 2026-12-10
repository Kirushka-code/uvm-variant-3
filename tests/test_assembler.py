"""Тесты языка ассемблера и промежуточного представления."""

import unittest
from pathlib import Path

from src.assembler import format_fields, parse_program

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SPEC_FIELDS = [
    (48, 509, 800),
    (84, 2, 186, 30),
    (77, 125, 826),
    (17, 30, 303, 705, 841),
]


class AssemblerTests(unittest.TestCase):
    """Проверка синтаксиса, значений полей и обработки ошибок."""

    def test_specification(self):
        """Сравнить все кортежи полей с тестами из задания."""
        source = (EXAMPLES / "spec.asm").read_text(encoding="utf-8")
        self.assertEqual(parse_program(source), SPEC_FIELDS)

    def test_format(self):
        """Проверить вывод полей с заданными именами."""
        self.assertEqual(format_fields(SPEC_FIELDS[0]), "A=48, B=509, C=800")

    def test_comments(self):
        """Проверить пропуск комментариев и поддержку верхнего регистра."""
        text = "; комментарий\n\nLOAD\t509, 800 ; значение\n"
        self.assertEqual(parse_program(text), [SPEC_FIELDS[0]])

    def test_invalid_operands(self):
        """Проверить отклонение неверных команд и операндов."""
        invalid = ["jump 1", "load 1", "load -1, 2", "read 64, 1, 2",
                   "load 1, 67108864", "write 4294967296, 1", "load 1, x"]
        for source in invalid:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    parse_program(source)
