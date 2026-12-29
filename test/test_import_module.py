"""Student programs can finish before the end of the file."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from tester import import_module


class TestImportModule(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.program = Path(directory.name) / "student.py"

    def test_clean_exit_keeps_output_and_module_state(self):
        for call in ("sys.exit()", "sys.exit(0)"):
            with self.subTest(call=call):
                self.program.write_text(
                    f"import sys\nanswer = 42\nprint(answer)\n{call}\nanswer = 0\n",
                    encoding="utf-8",
                )
                with redirect_stdout(StringIO()) as output:
                    module = import_module(
                        self.program.parent, "student", allow_exit=True
                    )
                self.assertEqual(output.getvalue(), "42\n")
                self.assertEqual(module.answer, 42)

    def test_exit_still_propagates_by_default(self):
        self.program.write_text("raise SystemExit\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            import_module(self.program.parent, "student")

    def test_unsuccessful_exit_still_propagates_when_allowed(self):
        for code in (1, "invalid input", "", 0.0):
            with self.subTest(code=code):
                self.program.write_text(
                    f"raise SystemExit({code!r})\n", encoding="utf-8"
                )
                with self.assertRaises(SystemExit) as raised:
                    import_module(self.program.parent, "student", allow_exit=True)
                self.assertEqual(raised.exception.code, code)
