"""Преобразование алгебраических команд в промежуточный код."""

import re
from typing import Tuple

from .isa import FIELD_NAMES, LOAD, OPERAND_WIDTHS, READ, STORE, SUBTRACT
from .isa import Instruction

COMMAND_PATTERNS = {
    LOAD: r"r(?P<C>[0-9]+)\s*=\s*(?P<B>[0-9]+)",
    READ: r"r(?P<C>[0-9]+)\s*=\s*mem\[\s*(?P<B>[0-9]+)\s*\]",
    STORE: r"mem\[\s*r(?P<B>[0-9]+)\s*\]\s*=\s*r(?P<C>[0-9]+)",
    SUBTRACT: (
        r"r(?P<target>[0-9]+)\s*=\s*r(?P<C>[0-9]+)\s*-\s*"
        r"mem\[\s*r(?P<B>[0-9]+)\s*\+\s*(?P<D>[0-9]+)\s*\]"
    ),
}


def read_operands(match, opcode):
    """Прочитать числа и проверить диапазон каждого поля."""
    fields = zip(FIELD_NAMES[1:], OPERAND_WIDTHS[opcode])
    operands = []
    for field, width in fields:
        value = int(match[field])
        limit = (1 << width) - 1
        if value > limit:
            raise ValueError(f"{field}={value}: допустимый диапазон 0..{limit}")
        operands.append(value)
    return tuple(operands)


def parse_instruction(text):
    """Распознать одну команду без комментария."""
    for opcode, pattern in COMMAND_PATTERNS.items():
        match = re.fullmatch(pattern, text)
        if match is None:
            continue
        operands = read_operands(match, opcode)
        if opcode == SUBTRACT and int(match["target"]) != int(match["C"]):
            raise ValueError("при вычитании регистр слева должен совпадать с C")
        return Instruction(opcode, operands)
    raise ValueError("неизвестная команда или неверный синтаксис")


def parse_program(source) -> Tuple[Instruction, ...]:
    """Разобрать программу, пропуская пустые строки и комментарии."""
    instructions = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        text = line.partition("#")[0].strip()
        if not text:
            continue
        try:
            instructions.append(parse_instruction(text))
        except ValueError as error:
            raise ValueError(f"строка {line_number}: {error}") from error
    return tuple(instructions)
