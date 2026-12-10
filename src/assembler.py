"""Ассемблер учебной виртуальной машины с интерфейсом командной строки."""

import argparse
from pathlib import Path

from src.encoder import encode_program, format_bytes
from src.isa import COMMAND_SIZE, FIELD_NAMES, FORMATS, validate_fields


def parse_line(line: str) -> tuple[int, ...] | None:
    """Разобрать мнемонику и десятичные операнды через запятую."""
    text = line.partition(";")[0].strip()
    if not text:
        return None
    mnemonic, _, raw = text.replace("\t", " ").partition(" ")
    mnemonic = mnemonic.lower()
    if mnemonic not in FORMATS:
        raise ValueError(f"Неизвестная команда: {mnemonic}")
    operands = tuple(int(item.strip(), 10) for item in raw.split(","))
    fmt = FORMATS[mnemonic]
    validate_fields(fmt, operands)
    return (fmt.opcode, *operands)


def parse_program(text: str) -> list[tuple[int, ...]]:
    """Преобразовать исходный текст в кортежи полей от A до E."""
    result = []
    for number, line in enumerate(text.splitlines(), start=1):
        try:
            instruction = parse_line(line)
        except ValueError as error:
            raise ValueError(f"Строка {number}: {error}") from error
        if instruction is not None:
            result.append(instruction)
    return result


def format_fields(instruction: tuple[int, ...]) -> str:
    """Оформить промежуточное представление по образцу спецификации."""
    fields = zip(FIELD_NAMES, instruction)
    return ", ".join(f"{name}={value}" for name, value in fields)


def arguments() -> argparse.ArgumentParser:
    """Описать параметры командной строки ассемблера."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Исходный файл программы")
    parser.add_argument("output", type=Path, help="Выходной двоичный файл")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--ir", action="store_true",
        help="Вывести промежуточное представление (этап 1)",
    )
    modes.add_argument(
        "--test", action="store_true",
        help="Вывести машинный код в байтовом формате (этап 2)",
    )
    return parser


def write_binary(output: Path, data: bytes, show_bytes: bool) -> None:
    """Сохранить машинный код и вывести его размер и байты по запросу."""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    if show_bytes:
        for start in range(0, len(data), COMMAND_SIZE):
            print(format_bytes(data[start:start + COMMAND_SIZE]))
    print(f"Размер двоичного файла: {len(data)} байт")


def main() -> None:
    """Выполнить трансляцию в выбранном режиме командной строки."""
    parser = arguments()
    args = parser.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8-sig"))
        if args.ir:
            for instruction in program:
                print(format_fields(instruction))
        else:
            data = encode_program(program)
            write_binary(args.output, data, args.test)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
