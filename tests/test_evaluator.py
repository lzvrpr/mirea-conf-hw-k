"""Тесты вычисления констант."""

import unittest

from src.evaluator import build_constants, evaluate
from src.model import (
    Array,
    ConfigError,
    Number,
    String,
)
from src.parser import parse


def run(text):
    """Разобрать и вычислить конфигурацию."""
    return build_constants(parse(text))


class EvaluateTest(unittest.TestCase):
    """Проверка значений и встроенных функций."""

    def test_literals(self):
        """Литералы остаются без изменений."""
        result = dict(run('a = 2.5; b = @"s";'))
        self.assertEqual(result["a"], Number("2.5"))
        self.assertEqual(result["b"], String("s"))

    def test_addition(self):
        """Сложение чисел даёт сумму."""
        result = dict(run("a = 2.; b = !(a + 0.5);"))
        self.assertEqual(result["b"].value, 2.5)

    def test_string_addition(self):
        """Сложение строк склеивает их."""
        result = dict(run('a = @"x"; b = !(a + @"y");'))
        self.assertEqual(result["b"].text, "xy")

    def test_reference_chain(self):
        """Ссылки разрешаются по порядку объявления."""
        result = dict(run("a = 1.; b = !(a + 1.); c = !(b + 1.);"))
        self.assertEqual(result["c"].value, 3.0)

    def test_max_numbers(self):
        """Функция max выбирает наибольшее число."""
        result = dict(run("a = !(max(1., 9., 4.));"))
        self.assertEqual(result["a"], Number("9."))

    def test_max_strings(self):
        """Функция max сравнивает строки лексикографически."""
        result = dict(run('a = !(max(@"ab", @"aa"));'))
        self.assertEqual(result["a"].text, "ab")

    def test_concat(self):
        """Функция concat склеивает строки и числа."""
        result = dict(run('a = !(concat(@"v", 2., @"!"));'))
        self.assertEqual(result["a"].text, "v2.!")

    def test_array_values(self):
        """Значения массива вычисляются поэлементно."""
        result = dict(run("n = 2.; a = { !(n + 1.), 5. };"))
        self.assertEqual(result["a"].items[0].value, 3.0)
        self.assertEqual(result["a"].items[1], Number("5."))

    def test_nested_array(self):
        """Вложенный массив вычисляется."""
        result = dict(run("a = { { 1. } };"))
        self.assertIsInstance(result["a"].items[0], Array)

    def test_undefined_name(self):
        """Ссылка на неизвестную константу — ошибка."""
        with self.assertRaises(ConfigError):
            run("a = !(b + 1.);")

    def test_duplicate_name(self):
        """Повторное объявление константы — ошибка."""
        with self.assertRaises(ConfigError):
            run("a = 1.; a = 2.;")

    def test_mixed_addition(self):
        """Сложение числа и строки не определено."""
        with self.assertRaises(ConfigError):
            run('a = !(1. + @"s");')

    def test_empty_call(self):
        """Вызов без аргументов — ошибка."""
        with self.assertRaises(ConfigError):
            run("a = !(max());")

    def test_mixed_max(self):
        """Функция max не сравнивает числа со строками."""
        with self.assertRaises(ConfigError):
            run('a = !(max(1., @"s"));')

    def test_concat_array(self):
        """Функция concat не принимает массивы."""
        with self.assertRaises(ConfigError):
            run('a = !(concat(@"s", { 1. }));')

    def test_evaluate_literal(self):
        """Литерал вычисляется без окружения."""
        self.assertEqual(evaluate(Number("1."), None), Number("1."))

    def test_format_number(self):
        """Целые значения печатаются с обязательной точкой."""
        result = dict(run("a = !(1. + 1.);"))
        self.assertIn(".", result["a"].text)
        self.assertEqual(result["a"].value, 2.0)


if __name__ == "__main__":
    unittest.main()
