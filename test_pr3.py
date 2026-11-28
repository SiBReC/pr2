"""Тесты практической работы 3, вариант 1 — калькулятор."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cli_utils
import zad1


class CalculatorTests(unittest.TestCase):
    def test_all_operations(self):
        self.assertEqual(zad1.calculate(10, 5, "add"), 15)
        self.assertEqual(zad1.calculate(10, 5, "subtract"), 5)
        self.assertEqual(zad1.calculate(10, 5, "multiply"), 50)
        self.assertEqual(zad1.calculate(10, 4, "divide"), 2.5)

    def test_division_by_zero(self):
        with self.assertRaisesRegex(ZeroDivisionError, "Деление на ноль"):
            zad1.calculate(10, 0, "divide")

    def test_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, "Неизвестная операция"):
            zad1.calculate(10, 5, "unknown")


class CommandLineTests(unittest.TestCase):
    def run_main(self, arguments):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            exit_code = zad1.main(arguments)
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def test_multiply_example(self):
        code, output, _ = self.run_main(["10", "5", "--operation", "multiply"])
        self.assertEqual(code, 0)
        self.assertIn("First number: 10", output)
        self.assertIn("Second number: 5", output)
        self.assertIn("Operation: multiply", output)
        self.assertIn("Result: 50", output)

    def test_precision_and_verbose_example(self):
        code, output, _ = self.run_main(
            ["10", "3", "--operation", "divide", "--precision", "4", "--verbose"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Expression: 10 / 3", output)
        self.assertIn("Precision: 4", output)
        self.assertIn("Result: 3.3333", output)

    def test_errors_are_logged_and_return_nonzero(self):
        cases = (
            (["10", "0", "--operation", "divide"], "ZeroDivisionError"),
            (["abc", "2", "--operation", "add"], "ValueError"),
            (["1", "2", "--operation", "unknown"], "ValueError"),
            (["1", "2", "--operation", "add", "--precision", "16"], "ValueError"),
            (["1", "2"], "CommandLineError"),
        )
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "errors.log"
            with patch.object(cli_utils, "ERROR_LOG", log_path):
                for arguments, error_type in cases:
                    with self.subTest(arguments=arguments):
                        code, _, error_output = self.run_main(arguments)
                        self.assertEqual(code, 1)
                        self.assertIn("errors.log", error_output)
                        log_text = log_path.read_text(encoding="utf-8")
                        self.assertIn(error_type, log_text)
                        self.assertIn("Message: выполнение калькулятора", log_text)

                first_size = log_path.stat().st_size
                self.run_main(["1", "0", "--operation", "divide"])
                self.assertGreater(log_path.stat().st_size, first_size)


if __name__ == "__main__":
    unittest.main()
