"""Командный интерфейс ассемблера УВМ."""

import argparse
import sys
from pathlib import Path

from .isa import format_fields
from .parser import parse_program


def parse_arguments():
    """Получить пути входного и выходного файлов и флаг тестового режима."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 9")
    parser.add_argument("source", type=Path, help="исходная программа .asm")
    parser.add_argument("output", type=Path, help="путь к машинному коду")
    parser.add_argument("--test", action="store_true", help="показать поля")
    return parser.parse_args()


def main():
    """Прочитать программу и вывести поля в тестовом режиме."""
    args = parse_arguments()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")
    if args.test:
        for instruction in program:
            print(format_fields(instruction))


if __name__ == "__main__":
    main()
