"""Форматы команд и проверка полей варианта 3."""

from dataclasses import dataclass

COMMAND_SIZE = 14
OPCODE_BITS = 7
ADDRESS_BITS = 32
OFFSET_BITS = 6
CONSTANT_BITS = 26
LOAD = 48
READ = 84
WRITE = 77
ADD = 17
MIN_VALUE = 0


@dataclass(frozen=True)
class Format:
    """Код операции и разрядности операндов (поля от B до E)."""

    opcode: int
    widths: tuple[int, ...]


FORMATS = {
    "load": Format(LOAD, (ADDRESS_BITS, CONSTANT_BITS)),
    "read": Format(READ, (OFFSET_BITS, ADDRESS_BITS, ADDRESS_BITS)),
    "write": Format(WRITE, (ADDRESS_BITS, ADDRESS_BITS)),
    "add": Format(ADD, (OFFSET_BITS, ADDRESS_BITS, ADDRESS_BITS,
                        ADDRESS_BITS)),
}
BY_OPCODE = {fmt.opcode: fmt for fmt in FORMATS.values()}
FIELD_NAMES = "ABCDE"


def mask(width: int) -> int:
    """Вернуть маску из заданного количества младших битов."""
    return (1 << width) - 1


def validate_fields(fmt: Format, operands: tuple[int, ...]) -> None:
    """Проверить количество операндов и допустимые диапазоны значений."""
    if len(operands) != len(fmt.widths):
        raise ValueError(f"Ожидается операндов: {len(fmt.widths)}")
    for name, value, width in zip(FIELD_NAMES[1:], operands, fmt.widths):
        if not MIN_VALUE <= value <= mask(width):
            raise ValueError(
                f"Поле {name}: допустимый диапазон 0..{mask(width)}"
            )
