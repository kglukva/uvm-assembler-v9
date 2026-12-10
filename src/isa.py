"""Поля команд УВМ в порядке от младших разрядов к старшим."""

from dataclasses import dataclass
from typing import Tuple

SUBTRACT = 1
LOAD = 2
STORE = 7
READ = 8

OPCODE_BITS = 4
REGISTER_BITS = 3

FIELD_NAMES = "ABCD"
OPERAND_WIDTHS = {
    LOAD: (15, REGISTER_BITS),
    READ: (20, REGISTER_BITS),
    STORE: (REGISTER_BITS, REGISTER_BITS),
    SUBTRACT: (REGISTER_BITS, REGISTER_BITS, 8),
}


@dataclass(frozen=True)
class Instruction:
    """Код операции и операнды в порядке полей B, C и, при наличии, D."""

    opcode: int
    operands: Tuple[int, ...]


def format_fields(instruction):
    """Вывести код операции и операнды в формате спецификации."""
    values = (instruction.opcode, *instruction.operands)
    return ", ".join(f"{name}={value}"
                     for name, value in zip(FIELD_NAMES, values))
