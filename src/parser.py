"""Разбор текста конфигурации с помощью Lark.

Зачем нужен: второй шаг конвейера — из текста получается дерево
объектов модели. Lark строит дерево по GRAMMAR, а Builder сразу
превращает его в Number, String, Array, Reference, Addition, Call
и Constant.

Границы: модуль не вычисляет выражения и не проверяет типы — это
работа evaluator.py. Здесь ловятся только синтаксис и
зарезервированные имена.
"""

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

from .grammar import GRAMMAR
from .model import (
    Addition,
    Array,
    Call,
    ConfigError,
    Constant,
    Number,
    Reference,
    String,
)


class Builder(Transformer):
    """Превратить дерево разбора Lark в объекты модели.

    Зачем нужен: Transformer обходит дерево снизу вверх, поэтому к
    моменту вызова правила его потомки уже стали объектами модели.

    Границы: методы только собирают узлы; проверка типов и ссылок
    отложена до evaluator.py.
    """

    def number(self, items):
        """Собрать Number из лексемы NUMBER.

        Зачем нужен: грамматика даёт терминал как Token, а модель ждёт
        строку; float из неё вычислит сам Number.

        Возвращает: Number с текстом лексемы.

        Бросает: ValueError, если текст лексемы не число; грамматика
        такого не допускает.
        """
        return Number(str(items[0]))

    def string(self, items):
        """Собрать String, сняв обрамление с лексемы STRING.

        Зачем нужен: модель хранит содержимое без кавычек, чтобы
        evaluator.py и xmlout.py работали с чистым текстом.

        Как работает: срез [2:-1] отбрасывает @", открывающую кавычку и
        завершающую кавычку.

        Возвращает: String с текстом внутри кавычек.

        Границы: экранированных кавычек грамматика не допускает.
        """
        return String(str(items[0])[2:-1])

    def array(self, items):
        """Собрать Array из уже разобранных элементов.

        Зачем нужен: правило array приходит списком значений с None на
        местах пустых позиций, а модель ждёт только реальные элементы.

        Как работает: отбрасывает None и передаёт остаток в Array, который
        сам копирует список.

        Возвращает: Array в порядке элементов.
        """
        return Array(item for item in items if item is not None)

    def _name_token(self, token):
        """Превратить терминал NAME в Reference на константу.

        Зачем нужен: имя в выражении — это ссылка, а не строка; так
        evaluator.py отличает обращение к константе от String.

        Возвращает: Reference с именем из лексемы.

        Границы: существование имени здесь не проверяется.
        """
        return Reference(str(token))

    NAME = _name_token

    def call(self, items):
        """Собрать Call из имени функции и разобранных аргументов.

        Зачем нужен: правило call приходит списком, где первым стоит FUNC,
        а дальше идут аргументы и возможные None.

        Как работает: берёт items[0] как имя, остальные непустые элементы
        передаёт в Call.

        Возвращает: Call с именем max или concat.

        Границы: набор и типы аргументов здесь не проверяются — это
        делает call в evaluator.py.
        """
        arguments = [item for item in items[1:] if item is not None]
        return Call(str(items[0]), arguments)

    def expr(self, items):
        """Свернуть цепочку слагаемых в левоассоциативную Addition.

        Зачем нужен: правило expr: term ("+" term)* даёт плоский список,
        а вычислять удобнее бинарное дерево.

        Как работает: накапливает result = Addition(result, item) слева
        направо, поэтому a + b + c читается как (a + b) + c.

        Возвращает: первое слагаемое или накопленную Addition.
        """
        result = items[0]
        for item in items[1:]:
            result = Addition(result, item)
        return result

    def expression(self, items):
        """Раскрыть скобки константного выражения.

        Зачем нужен: правило "!(" expr ")" служит только для группировки;
        сами скобки в дереве не нужны.

        Возвращает: единственный элемент items — содержимое скобок.
        """
        return items[0]

    def statement(self, items):
        """Собрать Constant из имени и правой части объявления.

        Зачем нужен: превращает разобранное NAME = value в узел модели,
        который дальше вычисляет evaluator.py.

        Как работает: имя берёт из Reference (items[0].name), значение —
        из items[1].

        Возвращает: Constant с именем и правой частью.
        """
        return Constant(items[0].name, items[1])

    def start(self, items):
        """Вернуть все объявления файла по порядку.

        Зачем нужен: это корень дерева; его список parser.parse отдаёт
        как результат разбора.

        Возвращает: список Constant в порядке появления в тексте.

        Границы: пустой файл грамматикой не допускается — нужен statement+.
        """
        return list(items)


def build_parser():
    """Создать парсер Lark по встроенной грамматике.

    Зачем нужна: держит настройку LALR и подключение Builder в одном
    месте; parse вызывает её на каждый разбор.

    Возвращает: Lark с parser="lalr" и готовым Builder.

    Границы: парсер собирается заново при каждом вызове, без кеша.
    """
    return Lark(GRAMMAR, parser="lalr", transformer=Builder())


def parse(text):
    """Разобрать текст конфигурации и вернуть список констант.

    Зачем нужна: главная точка входа модуля; main.convert передаёт
    сюда весь текст файла.

    Как работает: строит парсер, переводит UnexpectedInput в
    ConfigError с позицией, затем запрещает имена max и concat.

    Возвращает: список Constant в порядке объявлений.

    Бросает: ConfigError при синтаксической ошибке или занятом имени.
    """
    try:
        constants = build_parser().parse(text)
    except UnexpectedInput as error:
        line = getattr(error, "line", None)
        column = getattr(error, "column", None)
        token = getattr(error, "token", "")
        message = f"синтаксическая ошибка около {token!r}"
        raise ConfigError(message, line, column) from error
    for constant in constants:
        if constant.name in ("max", "concat"):
            raise ConfigError(
                f"имя {constant.name!r} зарезервировано под функцию"
            )
    return constants
