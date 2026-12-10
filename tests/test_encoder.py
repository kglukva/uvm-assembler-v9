"""Сверка машинного кода с примерами и границами полей УВМ."""

import unittest
from pathlib import Path

from src.encoder import encode_instruction, format_bytes
from src.parser import parse_program

SPEC_PROGRAM = Path(__file__).parent / "fixtures" / "spec.asm"
REFERENCE = (
    bytes.fromhex("82 37 30"),
    bytes.fromhex("78 2A 00 04"),
    bytes.fromhex("17 03"),
    bytes.fromhex("D1 02 00"),
)


class EncoderTests(unittest.TestCase):
    """Проверить позиции полей, размер и порядок байтов."""

    def test_reference_bytes(self):
        """Сравнить каждую команду с последовательностью из PDF."""
        program = parse_program(SPEC_PROGRAM.read_text(encoding="utf-8"))
        self.assertEqual(tuple(map(encode_instruction, program)), REFERENCE)

    def test_maximum_fields_and_padding(self):
        """Проверить старшие разряды операндов и нулевые биты заполнения."""
        cases = {
            "r7 = 32767": "F2 FF 3F",
            "r7 = mem[1048575]": "F8 FF FF 07",
            "mem[r7] = r7": "F7 03",
            "r7 = r7 - mem[r7+255]": "F1 FF 03",
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                (instruction,) = parse_program(source)
                self.assertEqual(encode_instruction(instruction),
                                 bytes.fromhex(expected))

    def test_display_format(self):
        """Каждый байт отображается двумя шестнадцатеричными цифрами."""
        self.assertEqual(format_bytes(REFERENCE[1]), "0x78, 0x2A, 0x00, 0x04")
