"""Проверка записи машинного кода через скрипт запуска."""

import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
SPEC_PROGRAM = PROJECT / "tests" / "fixtures" / "spec.asm"
SUCCESS = 0


def assemble(source, output, *options, directory=None):
    """Запустить CLI и вернуть код завершения и потоки вывода."""
    return subprocess.run(
        [str(PROJECT / "run.sh"), str(source), str(output), *options],
        cwd=directory,
        capture_output=True,
        text=True,
        check=False,
    )


class CliTests(unittest.TestCase):
    """Сравнить вывод, содержимое файлов и обработку ошибок."""

    def setUp(self):
        """Подготовить временный каталог для входных и выходных файлов."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        self.output = self.directory / "program.bin"

    def test_test_mode_writes_file_and_displays_bytes(self):
        """Проверить 12 байтов на диске и их представление в stdout."""
        result = assemble(SPEC_PROGRAM, self.output, "--test")
        self.assertEqual(result.returncode, SUCCESS, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(self.output.read_bytes(),
                         bytes.fromhex("82 37 30 78 2A 00 04 17 03 D1 02 00"))
        self.assertEqual(result.stdout.splitlines(), [
            "Ассемблировано команд: 4",
            "0x82, 0x37, 0x30",
            "0x78, 0x2A, 0x00, 0x04",
            "0x17, 0x03",
            "0xD1, 0x02, 0x00",
        ])

    def test_normal_mode_displays_count(self):
        """Обычный запуск записывает файл и выводит только число команд."""
        result = assemble(SPEC_PROGRAM, self.output)
        self.assertEqual(result.returncode, SUCCESS, result.stderr)
        self.assertEqual(result.stdout, "Ассемблировано команд: 4\n")
        self.assertTrue(self.output.is_file())

    def test_invalid_source_preserves_output(self):
        """При ошибке ассемблирования прежний файл не повреждается."""
        source = self.directory / "invalid.asm"
        source.write_text("r0 = 0\nr9 = 1", encoding="utf-8")
        self.output.write_bytes(b"old")
        result = assemble(source, self.output)
        self.assertNotEqual(result.returncode, SUCCESS)
        self.assertIn("строка 2", result.stderr)
        self.assertEqual(self.output.read_bytes(), b"old")

    def test_invalid_output_path(self):
        """Ошибка записи возвращает диагностику и ненулевой код."""
        result = assemble(SPEC_PROGRAM, self.directory / "missing" / "a.bin")
        self.assertNotEqual(result.returncode, SUCCESS)
        self.assertIn("Ошибка:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_source_and_output_collision(self):
        """Совпадающий выходной путь не перезаписывает исходник."""
        source = self.directory / "program.asm"
        source.write_text("r0 = 1", encoding="utf-8")
        result = assemble(source, source)
        self.assertNotEqual(result.returncode, SUCCESS)
        self.assertIn("пути должны различаться", result.stderr)
        self.assertEqual(source.read_text(encoding="utf-8"), "r0 = 1")

    def test_launch_uses_its_own_project(self):
        """Каталог вызова может содержать другой пакет с именем src."""
        foreign = self.directory / "src"
        foreign.mkdir()
        (foreign / "__init__.py").write_text("", encoding="utf-8")
        (foreign / "main.py").write_text(
            'raise RuntimeError("foreign module")\n', encoding="utf-8"
        )
        result = assemble(SPEC_PROGRAM, self.output, directory=self.directory)
        self.assertEqual(result.returncode, SUCCESS, result.stderr)
        self.assertTrue(self.output.is_file())
