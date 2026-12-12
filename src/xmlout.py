"""Преобразование вычисленных констант в XML.

Зачем нужен: последний шаг конвейера — из пар имя-значение
получается документ. Теги заданы здесь: configuration, constant,
number, string, array, item.

Границы: модуль получает уже вычисленные значения, поэтому
Reference и Call сюда не доходят.
"""

from xml.etree import ElementTree

from .model import Array, Number, String


def value_element(value):
    """Построить элемент XML для готового значения.

    Зачем нужна: рекурсивно переводит значение модели в тег;
    build_tree вызывает её для каждой константы.

    Как работает: Number даёт number с исходным text, String —
    string с содержимым, Array — array из обёрток item, внутри
    которых снова value_element.

    Возвращает: ElementTree.Element нужного тега.

    Бросает: TypeError для значения, которого нет в модели.
    """
    if isinstance(value, Number):
        element = ElementTree.Element("number")
        element.text = value.text
        return element
    if isinstance(value, String):
        element = ElementTree.Element("string")
        element.text = value.text
        return element
    if isinstance(value, Array):
        element = ElementTree.Element("array")
        for item in value.items:
            wrapper = ElementTree.Element("item")
            wrapper.append(value_element(item))
            element.append(wrapper)
        return element
    raise TypeError(f"неизвестное значение {value!r}")


def build_tree(constants):
    """Собрать дерево XML из списка пар «имя, значение».

    Зачем нужна: отделяет структуру документа от печати в текст,
    чтобы to_xml мог сначала расставить отступы.

    Как работает: создаёт корень configuration и по паре добавляет
    constant с атрибутом name и вложенным значением.

    Возвращает: корневой ElementTree.Element.

    Границы: имена констант попадают в атрибут без экранирования —
    этим занимается tostring.
    """
    root = ElementTree.Element("configuration")
    for name, value in constants:
        element = ElementTree.Element("constant", {"name": name})
        element.append(value_element(value))
        root.append(element)
    return root


def to_xml(constants):
    """Вернуть XML-текст с отступами по два пробела на уровень.

    Зачем нужна: единственная точка превращения пар в текст для
    main.

    Как работает: build_tree собирает дерево, indent расставляет
    отступы, tostring печатает его как unicode без объявления
    кодировки.

    Возвращает: строку XML с отступами и без заголовка кодировки.

    Границы: специальные символы внутри строк экранирует
    ElementTree.
    """
    root = build_tree(constants)
    ElementTree.indent(root, space="  ")
    return ElementTree.tostring(root, encoding="unicode")
