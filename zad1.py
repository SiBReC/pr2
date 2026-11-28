"""Вариант 1. Консольный калькулятор с аргументами командной строки."""

import math
import sys

from cli_utils import (
    LoggingArgumentParser,
    ask_continue,
    format_number,
    log_error,
    parse_float,
    parse_precision,
    run_cli,
    run_interactive,
)

OPERATIONS = {
    "add": ("+", lambda a, b: a + b),
    "subtract": ("-", lambda a, b: a - b),
    "multiply": ("*", lambda a, b: a * b),
    "divide": ("/", lambda a, b: a / b),
}
INTERACTIVE_OPERATIONS = {
    "+": OPERATIONS["add"][1],
    "-": OPERATIONS["subtract"][1],
    "*": OPERATIONS["multiply"][1],
    "/": OPERATIONS["divide"][1],
    "//": lambda a, b: a // b,
    "%": lambda a, b: a % b,
    "^": math.pow,
}


def calculate(first, second, operation):
    """Выполняет выбранную операцию и проверяет результат."""
    try:
        function = OPERATIONS[operation][1]
    except KeyError as error:
        raise ValueError(
            f"Неизвестная операция {operation!r}. "
            f"Доступно: {', '.join(OPERATIONS)}"
        ) from error
    try:
        result = function(first, second)
    except ZeroDivisionError as error:
        raise ZeroDivisionError("Деление на ноль невозможно") from error
    if not math.isfinite(result):
        raise ValueError("Результат вычисления не является конечным числом")
    return result


def build_parser():
    parser = LoggingArgumentParser(
        description="Калькулятор: сложение, вычитание, умножение и деление."
    )
    parser.add_argument("first", help="первое число")
    parser.add_argument("second", help="второе число")
    parser.add_argument(
        "--operation",
        required=True,
        metavar="OPERATION",
        help="операция: add, subtract, multiply или divide",
    )
    parser.add_argument(
        "--precision",
        default="2",
        metavar="N",
        help="знаков после запятой, от 0 до 15 (по умолчанию: 2)",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="вывести подробности вычисления"
    )
    return parser


def run_calculation(args):
    first = parse_float(args.first, "Первое число")
    second = parse_float(args.second, "Второе число")
    precision = parse_precision(args.precision)
    operation = args.operation.strip().lower()
    result = calculate(first, second, operation)
    symbol = OPERATIONS[operation][0]

    print(f"First number: {format_number(first)}")
    print(f"Second number: {format_number(second)}")
    print(f"Operation: {operation}")
    if args.verbose:
        print(
            f"Expression: {format_number(first)} {symbol} "
            f"{format_number(second)}"
        )
        print(f"Precision: {precision}")
    print(f"Result: {format_number(result, precision)}")


def interactive():
    while True:
        try:
            first = parse_float(input("Введите первое число: "), "Первое число")
            operation = input("Введите операцию (+, -, *, /, //, %, ^): ").strip()
            second = parse_float(input("Введите второе число: "), "Второе число")
            if operation not in INTERACTIVE_OPERATIONS:
                raise ValueError(f"Неизвестная операция: {operation!r}")
            result = INTERACTIVE_OPERATIONS[operation](first, second)
            if not math.isfinite(result):
                raise ValueError("Результат не является конечным числом")
            print("Результат:", format_number(result, 15))
        except (ValueError, ZeroDivisionError, OverflowError) as error:
            log_error(error, "интерактивное вычисление в калькуляторе")
            print(f"Ошибка: {error}")

        if not ask_continue("Хотите выполнить ещё одну операцию? (да/нет): "):
            break
    print("Работа программы завершена.")


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else argv
    if not arguments:
        return run_interactive(interactive, "интерактивный режим калькулятора")
    return run_cli(
        build_parser(),
        run_calculation,
        "выполнение калькулятора через командную строку",
        arguments,
    )


if __name__ == "__main__":
    sys.exit(main())
