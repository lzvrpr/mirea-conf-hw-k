"""Точка входа первого этапа: разбор без вычислений.

Зачем нужен: связывает config, parser и печать, показывая, что
текст уже превращается в объявления. XML появится на следующем
этапе.

Границы: convert печатает repr значения и не вычисляет выражения.
"""

import sys

from src import config, model, parser

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_CONFIG = 3


def convert(text):
    """Разобрать текст и вернуть строки объявленных констант.

    Зачем нужна: промежуточный результат этапа — видно, что вернул
    парсер, ещё до появления evaluator и xmlout.

    Как работает: parse даёт список Constant; каждая строка собирается
    как «имя = repr(value)» и склеивается через перевод строки.

    Возвращает: многострочный текст, по строке на константу.

    Бросает: ConfigError из parser.parse при ошибке разбора.
    """
    tree = parser.parse(text)
    return "\n".join(
        f"{constant.name} = {constant.value!r}" for constant in tree
    )


def main(argv=None):
    """Прочитать файл, напечатать разбор и вернуть код выхода.

    Зачем нужна: оболочка CLI для convert: разбирает аргументы,
    читает файл в UTF-8 и печатает результат в stdout.

    Как работает: ошибки параметров уходят в _usage_error с кодом 2,
    ошибки конфигурации и чтения — в stderr с кодом 3.

    Возвращает: EXIT_OK, EXIT_USAGE или EXIT_CONFIG.
    """
    try:
        options = config.parse_args(argv)
    except (ValueError, SystemExit) as error:
        return _usage_error(error)
    try:
        with open(options.input, encoding="utf-8") as source:
            text = source.read()
        print(convert(text))
    except (model.ConfigError, OSError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_CONFIG
    return EXIT_OK


def _usage_error(error):
    """Напечатать ошибку параметров и вернуть код 2.

    Зачем нужна: сводит два вида сбоя запуска к одному коду выхода,
    чтобы main не дублировал обработку.

    Как работает: для SystemExit ничего не печатает (argparse уже
    сделал это), для ValueError печатает текст в stderr.

    Возвращает: EXIT_USAGE всегда.
    """
    if isinstance(error, SystemExit):
        return EXIT_USAGE
    print(f"ошибка параметров: {error}", file=sys.stderr)
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
