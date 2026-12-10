"""Декодирование машинных команд в промежуточное представление."""

from src.encoder import BYTE_ORDER
from src.isa import BY_OPCODE, COMMAND_SIZE, OPCODE_BITS, mask


def decode_instruction(data: bytes) -> tuple[int, ...]:
    """Извлечь код операции и поля из одной 14-байтовой команды."""
    if len(data) != COMMAND_SIZE:
        raise ValueError("Неверный размер команды")
    word = int.from_bytes(data, BYTE_ORDER)
    opcode = word & mask(OPCODE_BITS)
    if opcode not in BY_OPCODE:
        raise ValueError(f"Неизвестный код операции: {opcode}")
    word >>= OPCODE_BITS
    operands = []
    for width in BY_OPCODE[opcode].widths:
        operands.append(word & mask(width))
        word >>= width
    if word:
        raise ValueError("Неиспользуемые биты команды должны быть нулевыми")
    return (opcode, *operands)
