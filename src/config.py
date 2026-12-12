"""Проверка параметров запуска транслятора конфигурации.

Зачем нужен: модуль первый в конвейере. Он получает argv от
main.py, проверяет наличие входного файла и отдаёт готовый Config.
Ни текста, ни дерева, ни XML здесь нет.

Границы: поддерживается единственный параметр --input; содержимое
файла модуль не читает.
"""

import argparse
import os


class Config:
    """Параметры запуска после проверки.

    Зачем нужен: main.py не работает с argparse напрямую, а получает
    один объект с уже проверенным путём к файлу. Ошибка параметров
    превращается в ValueError ещё до чтения конфигурации.

    Границы: хранит только путь input; остальных параметров нет.
    """

    def __init__(self, args):
        """Сохранить путь из --input и убедиться, что файл существует.

        Зачем нужен: переносит проверку в момент создания Config, чтобы
        main.py ловил ValueError вместе с ошибками argparse.

        Бросает: ValueError, если файла по указанному пути нет.
        """
        self.input = args.input
        if not os.path.isfile(self.input):
            raise ValueError(f"файл не найден: {self.input}")


def build_parser():
    """Собрать argparse-парсер с единственным обязательным --input.

    Зачем нужна: держит описание интерфейса командной строки в одном
    месте, чтобы main.py и тесты получали одинаковые подсказки.

    Возвращает: настроенный argparse.ArgumentParser с именем config2xml.
    """
    parser = argparse.ArgumentParser(
        prog="config2xml",
        description="Перевод конфигурации учебного языка в XML",
    )
    parser.add_argument(
        "--input",
        required=True,
        help="путь к файлу конфигурации",
    )
    return parser


def parse_args(argv=None):
    """Разобрать argv и вернуть проверенный Config.

    Зачем нужна: объединяет разбор аргументов и проверку файла в один
    вызов, который main.py оборачивает в try.

    Возвращает: Config с путём к существующему файлу.

    Бросает: SystemExit от argparse при неверных флагах и ValueError,
    если файл не найден.
    """
    return Config(build_parser().parse_args(argv))
