"""Точка входа: текст конфигурации превращается в XML.

Зачем нужен: собирает конвейер этапа — config, parser, evaluator
и xmlout — и даёт одну команду config2xml.

Границы: сам ничего не разбирает и не вычисляет, только
связывает модули и обрабатывает коды выхода.
"""

import sys

from src import config, evaluator, model, parser, xmlout

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_CONFIG = 3


def convert(text):
    """Перевести текст конфигурации в XML-текст.

    Зачем нужна: ровно тот путь, который проходит конвейер: текст ->
    дерево -> окружение -> XML. Её вызывают main и тесты.

    Как работает: parse даёт объявления, build_constants вычисляет
    их по порядку, to_xml печатает дерево с отступами.

    Возвращает: XML-текст без объявления кодировки.

    Бросает: ConfigError из parser или evaluator при ошибке языка.
    """
    tree = parser.parse(text)
    constants = evaluator.build_constants(tree)
    return xmlout.to_xml(constants)


def main(argv=None):
    """Прочитать файл, напечатать XML и вернуть код выхода.

    Зачем нужна: оболочка CLI для convert: проверяет аргументы,
    читает файл в UTF-8 и печатает XML в stdout.

    Как работает: ошибки параметров уходят в _usage_error с кодом 2,
    ConfigError и OSError — в stderr с кодом 3.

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
