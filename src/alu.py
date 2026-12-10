"""Арифметико-логическое устройство учебной виртуальной машины."""

from src.memory import Memory


def add(memory: Memory, offset: int, source: int, pointer: int,
        destination: int) -> None:
    """Сложить прямой и косвенный операнды и записать результат."""
    left = memory.read(source)
    right = memory.read(memory.read(pointer) + offset)
    memory.write(destination, left + right)
