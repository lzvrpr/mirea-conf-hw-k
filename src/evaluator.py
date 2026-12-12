"""Вычисление констант: от дерева к окружению.

Зачем нужен: третий шаг конвейера. Выражений на этом этапе ещё
нет, поэтому evaluate сводит литералы, массивы и ссылки, а Call
отвергает.

Границы: объявления обрабатываются по порядку, ссылка вперёд
запрещена; вычисленное значение попадает в Environment.
"""

from .model import (
    Array,
    Call,
    ConfigError,
    Number,
    Reference,
    String,
)


class Environment:
    """Таблица объявленных констант: имя -> значение.

    Зачем нужен: хранит уже вычисленные значения, чтобы Reference
    находил их по имени. Порядок объявлений задаёт build_constants.

    Границы: повторное объявление запрещено, ссылка вперёд невозможна,
    поэтому циклы по построению исключены.
    """

    def __init__(self):
        """Создать пустое окружение.

        Зачем нужен: build_constants начинает каждый файл с чистой таблицы,
        чтобы значения не переходили между разборами.

        Границы: словарь values создаётся пустым и живёт вместе с объектом.
        """
        self.values = {}

    def define(self, name, value):
        """Объявить константу, запретив повторное объявление.

        Зачем нужна: одно имя в файле должно встречаться один раз, иначе
        непонятно, какое значение считать действующим.

        Бросает: ConfigError, если имя уже есть в таблице.

        Границы: значение сохраняется как есть, без копирования и
        проверки типа.
        """
        if name in self.values:
            raise ConfigError(f"константа {name!r} уже объявлена")
        self.values[name] = value

    def lookup(self, name):
        """Найти значение константы по имени.

        Зачем нужна: Reference при вычислении заменяется значением из
        таблицы; других источников значений нет.

        Возвращает: значение, сохранённое define.

        Бросает: ConfigError, если имя не объявлено, в том числе при
        ссылке вперёд.
        """
        if name not in self.values:
            raise ConfigError(f"неизвестная константа {name!r}")
        return self.values[name]


def evaluate(value, environment):
    """Вычислить значение: литерал, массив или ссылку.

    Зачем нужна: единая точка сведения узла дерева к готовому
    значению; build_constants вызывает её для правой части каждого
    объявления.

    Как работает: Number и String возвращает как есть, Array вычисляет
    поэлементно, Reference ищет в окружении, Call на этом этапе
    отвергает.

    Возвращает: готовое значение модели.

    Бросает: ConfigError для Call и для неизвестного типа узла.
    """
    if isinstance(value, (Number, String)):
        return value
    if isinstance(value, Array):
        return Array(evaluate(item, environment) for item in value.items)
    if isinstance(value, Reference):
        return environment.lookup(value.name)
    if isinstance(value, Call):
        raise ConfigError("выражения появятся на следующем этапе")
    raise ConfigError(f"неизвестная конструкция {value!r}")


def build_constants(tree):
    """Вычислить объявления по порядку и вернуть список констант.

    Зачем нужна: связывает разбор и XML: после неё имена заменены
    значениями, а порядок файла сохранён.

    Как работает: заводит пустое Environment, для каждого Constant
    вычисляет value, регистрирует имя и добавляет пару в результат.

    Возвращает: список пар (имя, значение) в порядке объявления.

    Бросает: ConfigError из evaluate и define.
    """
    environment = Environment()
    result = []
    for constant in tree:
        value = evaluate(constant.value, environment)
        environment.define(constant.name, value)
        result.append((constant.name, value))
    return result
