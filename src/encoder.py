"""Упаковка полей команд и запись машинного кода."""

import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .isa import LOAD, OPCODE_BITS, OPERAND_WIDTHS, READ, STORE, SUBTRACT

COMMAND_BYTES = {LOAD: 3, READ: 4, STORE: 2, SUBTRACT: 3}


def encode_instruction(instruction):
    """Сместить операнды на позиции полей и записать байты младшим вперёд."""
    word = instruction.opcode
    shift = OPCODE_BITS
    widths = OPERAND_WIDTHS[instruction.opcode]
    for operand, width in zip(instruction.operands, widths):
        word |= operand << shift
        shift += width
    return word.to_bytes(COMMAND_BYTES[instruction.opcode], "little")


def format_bytes(command):
    """Вывести байты одной команды в шестнадцатеричном виде."""
    return ", ".join(f"0x{byte:02X}" for byte in command)


def write_binary(output, commands):
    """Заменить выходной файл после успешной записи всех команд."""
    with NamedTemporaryFile(dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.writelines(commands)
            stream.close()
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)
