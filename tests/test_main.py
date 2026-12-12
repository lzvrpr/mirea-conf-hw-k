"""Тесты точки входа командной строки."""

import contextlib
import io
import os
import shutil
import tempfile
import unittest
from xml.etree import ElementTree

import main
from src.evaluator import build_constants
from src.model import ConfigError
from src.parser import parse
from src.xmlout import to_xml


class MainTest(unittest.TestCase):
    """Проверка запуска на файлах."""

    def setUp(self):
        """Создать временный файл конфигурации."""
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "conf.cfg")
        self.write("x = 1.;")

    def tearDown(self):
        """Удалить временный каталог."""
        shutil.rmtree(self.dir)

    def write(self, text):
        """Записать текст конфигурации."""
        with open(self.path, "w", encoding="utf-8") as target:
            target.write(text)

    def call(self, argv):
        """Вызвать main и вернуть код с баннером вывода."""
        output = io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = main.main(argv)
        return code, output.getvalue()

    def test_success(self):
        """Корректная конфигурация печатает XML и код 0."""
        code, output = self.call(["--input", self.path])
        self.assertEqual(code, 0)
        root = ElementTree.fromstring(output)
        self.assertEqual(root.tag, "configuration")

    def test_missing_file(self):
        """Несуществующий файл — код 2."""
        code, _ = self.call(["--input", "/no/such.cfg"])
        self.assertEqual(code, 2)

    def test_syntax_error(self):
        """Синтаксическая ошибка — код 3."""
        self.write("x = ;")
        code, _ = self.call(["--input", self.path])
        self.assertEqual(code, 3)

    def test_no_arguments(self):
        """Запуск без параметров — код 2."""
        try:
            code, _ = self.call([])
        except SystemExit as error:
            code = error.code
        self.assertEqual(code, 2)

    def test_convert_returns_xml(self):
        """Функция convert переводит текст в XML."""
        text = main.convert("a = 2.; b = !(a + 1.);")
        root = ElementTree.fromstring(text)
        self.assertEqual(root[1][0].text, "3.0")


class ModuleTest(unittest.TestCase):
    """Проверка прямого вызова модулей."""

    def test_full_pipeline(self):
        """Разбор, вычисление и вывод согласованы."""
        tree = parse('name = @"n"; n = !(1. + 2.);')
        text = to_xml(build_constants(tree))
        root = ElementTree.fromstring(text)
        self.assertEqual(root[0][0].text, "n")
        self.assertEqual(root[1][0].text, "3.0")

    def test_error_has_position(self):
        """Синтаксическая ошибка содержит координаты."""
        with self.assertRaises(ConfigError) as context:
            parse("x = 1.\ny = ;")
        self.assertIsNotNone(context.exception.line)


if __name__ == "__main__":
    unittest.main()
