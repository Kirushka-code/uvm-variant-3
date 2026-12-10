"""Разреженная память данных с 32-битными адресами и CSV-дампом."""

import csv
from pathlib import Path

from src.isa import ADDRESS_BITS, MIN_VALUE, mask

MAX_ADDRESS = mask(ADDRESS_BITS)
DEFAULT_VALUE = 0


def validate_address(address: int) -> None:
    """Проверить принадлежность адреса адресному пространству УВМ."""
    if not MIN_VALUE <= address <= MAX_ADDRESS:
        raise ValueError(f"Недопустимый адрес памяти: {address}")


class Memory:
    """Хранить только записанные ячейки; остальные содержат ноль."""

    def __init__(self) -> None:
        """Создать пустую память данных."""
        self.cells: dict[int, int] = {}

    def read(self, address: int) -> int:
        """Получить значение ячейки по адресу."""
        validate_address(address)
        return self.cells.get(address, DEFAULT_VALUE)

    def write(self, address: int, value: int) -> None:
        """Записать значение в ячейку памяти по адресу."""
        validate_address(address)
        self.cells[address] = value


def validate_range(start: int, end: int) -> None:
    """Проверить границы включительного диапазона адресов."""
    validate_address(start)
    validate_address(end)
    if start > end:
        raise ValueError("Начальный адрес больше конечного")


def dump_memory(memory: Memory, output: Path, start: int, end: int) -> None:
    """Сохранить значения заданного диапазона адресов в CSV."""
    validate_range(start, end)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("address", "value"))
        for address in range(start, end + 1):
            writer.writerow((address, memory.read(address)))
