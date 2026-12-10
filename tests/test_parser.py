"""Проверка всех команд, полей и диапазонов варианта 9."""

import unittest
from pathlib import Path

from src.isa import Instruction, format_fields
from src.parser import parse_program

SPEC_PROGRAM = Path(__file__).parent / "fixtures" / "spec.asm"


class ParserTests(unittest.TestCase):
    """Сверить промежуточное представление с заданием."""

    def test_reference_fields(self):
        """Получить правильный порядок полей всех четырёх команд."""
        program = parse_program(SPEC_PROGRAM.read_text(encoding="utf-8"))
        self.assertEqual(program, (
            Instruction(2, (888, 6)),
            Instruction(8, (679, 4)),
            Instruction(7, (1, 6)),
            Instruction(1, (5, 5, 0)),
        ))
        self.assertEqual([format_fields(item) for item in program], [
            "A=2, B=888, C=6",
            "A=8, B=679, C=4",
            "A=7, B=1, C=6",
            "A=1, B=5, C=5, D=0",
        ])

    def test_field_bounds(self):
        """Принять минимальные и максимальные значения полей."""
        pairs = [
            ("r0 = 0", Instruction(2, (0, 0))),
            ("r7 = 32767", Instruction(2, (32767, 7))),
            ("r7 = mem[1048575]", Instruction(8, (1048575, 7))),
            ("mem[r7] = r0", Instruction(7, (7, 0))),
            ("r0 = r0 - mem[r7 + 255]", Instruction(1, (7, 0, 255))),
        ]
        for source, expected in pairs:
            with self.subTest(source=source):
                self.assertEqual(parse_program(source), (expected,))

    def test_out_of_range(self):
        """Отклонить переполнение каждого вида поля."""
        cases = [
            "r8 = 0", "r0 = 32768", "r0 = mem[1048576]",
            "mem[r8] = r0", "mem[r0] = r8", "r0 = r0 - mem[r0+256]",
        ]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, "диапазон"):
                    parse_program(source)

    def test_destinations_must_match(self):
        """Отклонить форму вычитания, которую УВМ не кодирует."""
        with self.assertRaisesRegex(ValueError, "совпадать с C"):
            parse_program("r0 = r1 - mem[r2 + 0]")

    def test_invalid_syntax_reports_line(self):
        """Указать строку первой ошибки после корректной команды."""
        cases = ("r0 = -1", "r0 = mem[0", "nop", "r0 = r1 + mem[r2+0]")
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, "строка 3:"):
                    parse_program(f"# комментарий\nr0 = 1\n{source}")

    def test_whitespace_and_comments(self):
        """Пропустить пустые строки и комментарии после команды."""
        source = " \n# комментарий\n  r0=mem[ 0 ] # хвост\n"
        self.assertEqual(parse_program(source), (Instruction(8, (0, 0)),))
        self.assertEqual(parse_program(" \n# нет команд"), ())
