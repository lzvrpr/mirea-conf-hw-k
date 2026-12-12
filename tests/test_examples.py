"""Тесты примеров конфигураций из каталога examples."""

import os
import unittest
from xml.etree import ElementTree

import main

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "examples")


def convert_file(name):
    """Перевести пример из examples в дерево XML."""
    with open(os.path.join(EXAMPLES, name), encoding="utf-8") as source:
        text = source.read()
    return ElementTree.fromstring(main.convert(text))


def constants_of(root):
    """Собрать словарь «имя константы → элемент значения»."""
    result = {}
    for element in root:
        result[element.get("name")] = element
    return result


class ExamplesTest(unittest.TestCase):
    """Проверка примеров: разбор, вычисления и вывод XML."""

    def test_server(self):
        """Веб-сервер: строки, числа, массив и concat со сложением."""
        constants = constants_of(convert_file("server.cfg"))
        self.assertEqual(constants["host"][0].text, "localhost")
        self.assertEqual(constants["port"][0].text, "8080.")
        self.assertEqual(constants["title"][0].text,
                         "server-prod")
        self.assertEqual(constants["retries"][0].text, "6.0")
        allowed = constants["allowed"][0]
        self.assertEqual([item[0].text for item in allowed],
                         ["80.", "443.", "8080."])

    def test_sensor(self):
        """Датчик: числа, массивы чисел и строк, max и сложение."""
        constants = constants_of(convert_file("sensor.cfg"))
        self.assertEqual(constants["device"][0].text, "sensor-A")
        self.assertEqual(constants["interval"][0].text, "2.5")
        self.assertEqual(constants["limit"][0].text, "10.0")
        self.assertEqual(constants["peak"][0].text, "4.")
        channels = constants["channels"][0]
        self.assertEqual([item[0].text for item in channels],
                         ["1.", "2.", "4."])
        labels = constants["labels"][0]
        self.assertEqual([item[0].text for item in labels],
                         ["temp", "humidity"])

    def test_literals(self):
        """Только литералы: числа, строки и массивы без вычислений."""
        constants = constants_of(convert_file("literals.cfg"))
        self.assertEqual(constants["host"][0].text, "localhost")
        self.assertEqual(constants["timeout"][0].text, "30.")
        allowed = constants["allowed"][0]
        self.assertEqual(len(allowed), 3)
        labels = constants["labels"][0]
        self.assertEqual([item[0].text for item in labels],
                         ["main", "backup"])


if __name__ == "__main__":
    unittest.main()
