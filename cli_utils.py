"""Общие функции для командной строки и журнала ошибок."""

import argparse
import math
import sys
from datetime import datetime
from pathlib import Path

ERROR_LOG = Path(__file__).with_name("errors.log")


class CommandLineError(Exception):
    """Ошибка разбора аргументов командной строки."""


class LoggingArgumentParser(argparse.ArgumentParser):
    """Передаёт ошибки argparse в общий обработчик вместо выхода без журнала."""

    def error(self, message):
        raise CommandLineError(message)


def parse_float(value, field_name="Значение"):
    """Преобразует строку в конечное число, поддерживая запятую."""
    try:
        number = float(str(value).strip().replace(",", "."))
    except ValueError as error:
        raise ValueError(f"{field_name} должно быть числом: {value!r}") from error
    if not math.isfinite(number):
        raise ValueError(f"{field_name} должно быть конечным числом")
    return number


def parse_int(value, field_name="Значение"):
    """Преобразует строку в целое число."""
    try:
        return int(str(value).strip())
    except ValueError as error:
        raise ValueError(f"{field_name} должно быть целым числом: {value!r}") from error


def parse_precision(value):
    """Проверяет допустимое количество знаков после запятой."""
    precision = parse_int(value, "Точность")
    if not 0 <= precision <= 15:
        raise ValueError("Точность должна быть от 0 до 15 знаков после запятой")
    return precision


def format_number(value, precision=2):
    """Форматирует результат без незначащих нулей в конце."""
    formatted = f"{value:.{precision}f}"
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return "0" if formatted == "-0" else formatted


def log_error(error, operation):
    """Добавляет ошибку в конец errors.log, сохраняя предыдущие записи."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with ERROR_LOG.open("a", encoding="utf-8") as log_file:
        log_file.write(
            f"[{timestamp}] {type(error).__name__}:\n"
            f"{error}\n"
            f"Message: {operation}.\n\n"
        )


def run_cli(parser, action, operation, argv=None):
    """Выполняет CLI-команду, выводит понятное сообщение и журналирует ошибки."""
    try:
        args = parser.parse_args(argv)
        action(args)
        return 0
    except Exception as error:
        log_error(error, operation)
        print(f"Ошибка: {error}", file=sys.stderr)
        print(f"Подробности записаны в {ERROR_LOG.name}", file=sys.stderr)
        return 1


def run_interactive(action, operation):
    """Записывает в журнал непредвиденные ошибки интерактивного режима."""
    try:
        action()
        return 0
    except (KeyboardInterrupt, EOFError):
        print("\nРабота программы завершена.")
        return 0
    except Exception as error:
        log_error(error, operation)
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


def ask_continue(question):
    """Задаёт вопрос до получения ответа «да» или «нет»."""
    while True:
        answer = input(question).strip().lower()
        if answer == "да":
            return True
        if answer == "нет":
            return False
        print("Напишите да или нет")
