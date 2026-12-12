"""Тесты преобразования в XML."""

import unittest
from xml.etree import ElementTree

from src.model import Array, Number, String
from src.xmlout import to_xml, value_element


class ValueElementTest(unittest.TestCase):
    """Проверка элементов значений."""

    def test_number(self):
        """Число становится элементом number."""
        element = value_element(Number("2.5"))
        self.assertEqual(element.tag, "number")
        self.assertEqual(element.text, "2.5")

    def test_string(self):
        """Строка становится элементом string."""
        element = value_element(String("s"))
        self.assertEqual(element.tag, "string")
        self.assertEqual(element.text, "s")

    def test_array_items(self):
        """Элементы массива обёрнуты в item."""
        element = value_element(Array([Number("1.")]))
        self.assertEqual(element.tag, "array")
        self.assertEqual(element[0][0].text, "1.")

    def test_unknown_value(self):
        """Неизвестное значение не превращается в XML."""
        with self.assertRaises(TypeError):
            value_element(object())


class ToXmlTest(unittest.TestCase):
    """Проверка итогового документа."""

    def test_structure(self):
        """Документ состоит из configuration и constant."""
        text = to_xml([("x", Number("1."))])
        root = ElementTree.fromstring(text)
        self.assertEqual(root.tag, "configuration")
        self.assertEqual(root[0].get("name"), "x")
        self.assertEqual(root[0][0].tag, "number")

    def test_escaping(self):
        """Спецсимволы строк экранируются."""
        text = to_xml([("s", String("a<b&c"))])
        self.assertIn("a&lt;b&amp;c", text)
        self.assertEqual(
            ElementTree.fromstring(text)[0][0].text, "a<b&c"
        )

    def test_empty_configuration(self):
        """Пустой список констант даёт пустой configuration."""
        root = ElementTree.fromstring(to_xml([]))
        self.assertEqual(len(root), 0)

    def test_indentation(self):
        """XML печатается с отступами."""
        text = to_xml([("x", Number("1."))])
        self.assertIn("\n  <constant", text)

    def test_array_document(self):
        """Массив попадает в документ целиком."""
        text = to_xml([("a", Array([String("x")]))])
        root = ElementTree.fromstring(text)
        self.assertEqual(root[0][0][0][0].text, "x")


if __name__ == "__main__":
    unittest.main()
