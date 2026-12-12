"""Тесты разбора конфигурации."""

import unittest

from src.evaluator import build_constants
from src.model import Addition, Array, Call, ConfigError, Number, Reference
from src.parser import parse


class ParseTest(unittest.TestCase):
    """Проверка грамматики на всех конструкциях языка."""

    def test_number(self):
        """Число разбирается с сохранением текста."""
        constant = parse("x = 10.;")[0]
        self.assertEqual(constant.name, "x")
        self.assertEqual(constant.value, Number("10."))

    def test_string(self):
        """Строка освобождается от обрамления."""
        constant = parse('s = @"text";')[0]
        self.assertEqual(constant.value.text, "text")

    def test_array(self):
        """Массив собирается из значений."""
        constant = parse("a = { 1., 2., 3. };")[0]
        self.assertIsInstance(constant.value, Array)
        self.assertEqual(len(constant.value.items), 3)

    def test_empty_array(self):
        """Пустой массив допустим."""
        constant = parse("a = { };")[0]
        self.assertEqual(constant.value.items, [])

    def test_nested_array(self):
        """Массивы вкладываются друг в друга."""
        constant = parse('a = { { 1. }, @"s" };')[0]
        self.assertIsInstance(constant.value.items[0], Array)
        self.assertEqual(constant.value.items[1].text, "s")

    def test_reference(self):
        """Имя внутри выражения превращается в ссылку."""
        constant = parse("y = !(x + 1.);")[0]
        self.assertIsInstance(constant.value, Addition)
        self.assertEqual(constant.value.left, Reference("x"))

    def test_sum_chain(self):
        """Цепочка слагаемых сворачивается слева направо."""
        constant = parse("y = !(a + b + c);")[0]
        self.assertIsInstance(constant.value.left, Addition)

    def test_call(self):
        """Вызов функции собирается с аргументами."""
        constant = parse("y = !(max(1., 2.));")[0]
        self.assertIsInstance(constant.value, Call)
        self.assertEqual(constant.value.name, "max")
        self.assertEqual(len(constant.value.arguments), 2)

    def test_without_semicolon(self):
        """Точка с запятой необязательна."""
        self.assertEqual(len(parse("x = 1.")), 1)

    def test_comments_ignored(self):
        """Комментарии пропускаются."""
        self.assertEqual(len(parse("# заметка\nx = 1.;")), 1)

    def test_unknown_function(self):
        """Неизвестная функция — синтаксическая ошибка с позицией."""
        with self.assertRaises(ConfigError) as context:
            parse("x = !(min(1., 2.));")
        self.assertIn("строка 1", str(context.exception))

    def test_broken_syntax(self):
        """Незакрытая скобка отмечается с позицией."""
        with self.assertRaises(ConfigError) as context:
            parse("x = !(1. + 2.;")
        self.assertIn("столбец", str(context.exception))

    def test_empty_call_arguments(self):
        """Пустой список аргументов не превращается в None."""
        constant = parse("x = !(max());")[0]
        self.assertEqual(constant.value.arguments, [])

    def test_call_without_arguments(self):
        """Вызов функции без аргументов — ошибка, а не падение."""
        with self.assertRaises(ConfigError):
            build_constants(parse("x = !(max());"))

    def test_empty_text(self):
        """Пустой текст не содержит объявлений."""
        with self.assertRaises(ConfigError):
            parse("")

    def test_reserved_names(self):
        """Имена max и concat нельзя объявлять как константы."""
        for name in ("max", "concat"):
            with self.subTest(name=name), self.assertRaises(ConfigError):
                parse(f"{name} = 1.;")


if __name__ == "__main__":
    unittest.main()
