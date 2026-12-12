"""Вычисление констант и константных выражений.

Зачем нужен: третий шаг конвейера. Здесь Reference заменяется
значением, Addition складывается, а Call выполняет max или
concat.

Границы: объявления идут по порядку, ссылка вперёд запрещена;
типы проверяются при операциях, а не при разборе.
"""

from .model import (
    Addition,
    Array,
    Call,
    ConfigError,
    Number,
    Reference,
    String,
    format_number,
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
    """Свести узел дерева к готовому значению.

    Зачем нужна: единая точка вычисления; build_constants вызывает
    её для правой части каждого объявления, а add и call —
    рекурсивно.

    Как работает: литералы возвращает как есть, Array считает
    поэлементно, Reference ищет в окружении, Addition вычисляет
    операнды и складывает, Call передаёт в call.

    Возвращает: значение модели — Number, String или Array.

    Бросает: ConfigError для неизвестного узла и из вложенных
    операций.
    """
    if isinstance(value, (Number, String)):
        return value
    if isinstance(value, Array):
        return Array(evaluate(item, environment) for item in value.items)
    if isinstance(value, Reference):
        return environment.lookup(value.name)
    if isinstance(value, Addition):
        return add(evaluate(value.left, environment),
                   evaluate(value.right, environment))
    if isinstance(value, Call):
        return call(value, environment)
    raise ConfigError(f"неизвестная конструкция {value!r}")


def add(left, right):
    """Сложить два значения: два числа или две строки.

    Зачем нужна: реализует оператор + языка; Addition вызывает её
    после вычисления операндов.

    Как работает: для чисел складывает value и форматирует результат
    через format_number, для строк склеивает text.

    Возвращает: новый Number или String.

    Бросает: ConfigError, если типы разные или это не число и не
    строка.
    """
    if isinstance(left, Number) and isinstance(right, Number):
        return Number(format_number(left.value + right.value))
    if isinstance(left, String) and isinstance(right, String):
        return String(left.text + right.text)
    raise ConfigError("сложение определено для чисел или строк")


def call(node, environment):
    """Выполнить встроенную функцию по имени узла.

    Зачем нужна: Call в дереве хранит имя и аргументы, а выбор
    поведения делает эта функция.

    Как работает: сначала вычисляет все аргументы через evaluate,
    проверяет непустоту, затем отдаёт их maximum или concatenate.

    Возвращает: результат maximum для max и concatenate для concat.

    Бросает: ConfigError, если аргументов нет.
    """
    arguments = [evaluate(item, environment) for item in node.arguments]
    if not arguments:
        raise ConfigError(f"функция {node.name} без аргументов")
    if node.name == "max":
        return maximum(arguments)
    return concatenate(arguments)


def maximum(arguments):
    """Вернуть наибольший аргумент среди чисел или строк.

    Зачем нужна: реализует встроенную функцию max, у которой все
    аргументы обязаны быть одного типа.

    Как работает: для всех Number берёт max по value, для всех
    String — по text; смесь типов отвергает.

    Возвращает: один из элементов arguments.

    Бросает: ConfigError, если типы смешаны; пустой список отсекает
    call.
    """
    if all(isinstance(item, Number) for item in arguments):
        return max(arguments, key=lambda item: item.value)
    if all(isinstance(item, String) for item in arguments):
        return max(arguments, key=lambda item: item.text)
    raise ConfigError("max определён для чисел или строк")


def concatenate(arguments):
    """Склеить аргументы в одну строку без разделителя.

    Зачем нужна: реализует встроенную функцию concat; числа при
    этом дают свою запись в тексте.

    Как работает: берёт text каждого аргумента по порядку и соединяет
    через пустую строку.

    Возвращает: новый String из склеенных частей.

    Бросает: ConfigError, если встретился не Number и не String,
    например Array.
    """
    parts = []
    for item in arguments:
        if isinstance(item, (String, Number)):
            parts.append(item.text)
        else:
            raise ConfigError("concat определён для чисел и строк")
    return String("".join(parts))


def build_constants(tree):
    """Вычислить объявления по порядку и вернуть список констант.

    Зачем нужна: связывает разбор и XML: после неё все выражения
    сведены к значениям, а порядок файла сохранён.

    Как работает: заводит пустое Environment, для каждого Constant
    вычисляет value, регистрирует имя и добавляет пару в результат.

    Возвращает: список пар (имя, значение) в порядке объявления.

    Бросает: ConfigError из evaluate, add, call и define.
    """
    environment = Environment()
    result = []
    for constant in tree:
        value = evaluate(constant.value, environment)
        environment.define(constant.name, value)
        result.append((constant.name, value))
    return result
