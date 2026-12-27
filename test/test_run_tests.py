"""Run plain unittest files through the same entry point as the CLI."""

import io
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tester import run_tests


class StandardTestCaseTests(unittest.TestCase):
    """Plain TestCase classes have no assignment or custom failure message."""

    def run_file(self, source):
        """Run a temporary module and capture the process status."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test_plain.py"
            path.write_text(source, encoding="utf-8")
            output = io.StringIO()
            with patch.object(sys, "argv", ["tester", directory]), redirect_stderr(output):
                with self.assertRaises(SystemExit) as exit_error:
                    run_tests.main()
            return exit_error.exception.code, output.getvalue()

    def run_plain(self, statement):
        return self.run_file(
            "import unittest\n"
            "class Plain(unittest.TestCase):\n"
            "    def test_plain(self):\n"
            f"        {statement}\n"
        )

    def test_success(self):
        status, output = self.run_plain("self.assertEqual(2 + 2, 4)")
        self.assertEqual(status, 0)
        self.assertIn("Ran 1 test", output)

    def test_failure(self):
        status, output = self.run_plain("self.fail('wrong answer')")
        self.assertEqual(status, 1)
        self.assertIn("AssertionError: wrong answer", output)

    def test_error(self):
        status, output = self.run_plain("raise ValueError('bad input')")
        self.assertEqual(status, 1)
        self.assertIn("ValueError: bad input", output)

    def test_exam_reporting_is_restored_after_plain_tests(self):
        self.run_plain("pass")
        status, output = self.run_file(
            "from tester import ExamTestCaseExam\n"
            "class Test1Sample(ExamTestCaseExam):\n"
            "    points_for_pass = 2\n"
            "    points_worth = 1\n"
            "    def test_a_answer(self):\n"
            "        'Check the answer'\n"
            "        self.assertTrue(True)\n"
        )
        self.assertEqual(status, 1)
        self.assertIn("You have achieved 1 points", output)
