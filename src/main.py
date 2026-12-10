"""Командный интерфейс ассемблера УВМ."""

import argparse
import sys
from pathlib import Path

from .encoder import encode_instruction, format_bytes, write_binary
from .parser import parse_program


def parse_arguments():
    """Получить пути входного и выходного файлов и флаг тестового режима."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 9")
    parser.add_argument("source", type=Path, help="исходная программа .asm")
    parser.add_argument("output", type=Path, help="путь к машинному коду")
    parser.add_argument("--test", action="store_true", help="показать байты")
    return parser.parse_args()


def main():
    """Ассемблировать программу и вывести количество команд и байты."""
    args = parse_arguments()
    try:
        if args.output.resolve() == args.source.resolve():
            raise ValueError("входной и выходной пути должны различаться")
        program = parse_program(args.source.read_text(encoding="utf-8"))
        commands = tuple(map(encode_instruction, program))
        write_binary(args.output, commands)
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")
    print(f"Ассемблировано команд: {len(commands)}")
    if args.test:
        for command in commands:
            print(format_bytes(command))


if __name__ == "__main__":
    main()
