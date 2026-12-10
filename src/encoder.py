"""Преобразование промежуточного представления в машинный код."""

from src.isa import BY_OPCODE, COMMAND_SIZE, OPCODE_BITS, validate_fields

BYTE_ORDER = "little"


def encode_instruction(instruction: tuple[int, ...]) -> bytes:
    """Упаковать поля команды в 14 байт в порядке little-endian."""
    if not instruction:
        raise ValueError("Пустая команда")
    opcode, *operands = instruction
    if opcode not in BY_OPCODE:
        raise ValueError(f"Неизвестный код операции: {opcode}")
    fmt = BY_OPCODE[opcode]
    validate_fields(fmt, tuple(operands))
    word = opcode
    shift = OPCODE_BITS
    for value, width in zip(operands, fmt.widths):
        word |= value << shift
        shift += width
    return word.to_bytes(COMMAND_SIZE, BYTE_ORDER)


def encode_program(program: list[tuple[int, ...]]) -> bytes:
    """Объединить машинные представления всех команд программы."""
    return b"".join(encode_instruction(item) for item in program)


def format_bytes(data: bytes) -> str:
    """Вывести байты в шестнадцатеричном формате спецификации."""
    return ", ".join(f"0x{value:02X}" for value in data)
