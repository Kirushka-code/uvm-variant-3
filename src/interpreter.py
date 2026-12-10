"""Интерпретатор УВМ с раздельной памятью команд и данных."""

import argparse
from pathlib import Path

from src.decoder import decode_instruction
from src.isa import ADD, COMMAND_SIZE, LOAD, READ, WRITE
from src.memory import Memory, dump_memory, validate_range


def execute(memory: Memory, instruction: tuple[int, ...]) -> None:
    """Выполнить базовую команду над памятью данных."""
    opcode, *operands = instruction
    if opcode == LOAD:
        address, constant = operands
        memory.write(address, constant)
    elif opcode == READ:
        offset, pointer, destination = operands
        address = memory.read(pointer) + offset
        memory.write(destination, memory.read(address))
    elif opcode == WRITE:
        source, pointer = operands
        memory.write(memory.read(pointer), memory.read(source))
    elif opcode == ADD:
        raise ValueError("Команда add будет реализована на этапе 4")
    else:
        raise ValueError(f"Неизвестный код операции: {opcode}")


def run_program(program: bytes) -> Memory:
    """Последовательно декодировать и выполнить команды из памяти команд."""
    if len(program) % COMMAND_SIZE:
        raise ValueError("Размер программы не кратен размеру команды")
    memory = Memory()
    for pc in range(0, len(program), COMMAND_SIZE):
        instruction = decode_instruction(program[pc:pc + COMMAND_SIZE])
        execute(memory, instruction)
    return memory


def arguments() -> argparse.ArgumentParser:
    """Описать пути к файлам и диапазон дампа памяти."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="Бинарная программа")
    parser.add_argument("output", type=Path, help="Выходной CSV-файл")
    parser.add_argument("start", type=int, help="Начальный адрес дампа")
    parser.add_argument("end", type=int, help="Конечный адрес дампа")
    return parser


def main() -> None:
    """Загрузить машинный код, выполнить его и сохранить дамп данных."""
    parser = arguments()
    args = parser.parse_args()
    try:
        validate_range(args.start, args.end)
        program = args.program.read_bytes()
        memory = run_program(program)
        dump_memory(memory, args.output, args.start, args.end)
        print(f"Выполнено команд: {len(program) // COMMAND_SIZE}")
        print(f"Дамп памяти сохранён: {args.output}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
