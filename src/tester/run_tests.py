"""
Custom test collecter, builder and runner used for examining students.
"""

import sys
import unittest

from . import sentry
from .cli_parser import parse
from .exam_test_case import ExamTestCase
from .exam_test_case_exam import ExamTestCaseExam
from .exam_test_result import ExamTestResult
from .exam_test_result_exam import ExamTestResultExam
from .exceptions import ContactError
from .helper_functions import get_testfiles, import_module

PASS = 1
NOT_PASS = 0
RESULT_CLASS = ExamTestResult


def get_testsuites_from_file(path_and_name):
    """
    Create TestSuite with testcases from a file
    """
    path, name = path_and_name
    module = import_module(path, name)

    tl = unittest.TestLoader()

    testsuite = tl.loadTestsFromModule(module)
    return testsuite


def build_testsuite(ARGS):
    """
    Create TestSuit with testcases.
    """
    global RESULT_CLASS
    RESULT_CLASS = ExamTestResult
    all_suites = unittest.TestSuite()

    for path_and_name in sorted(get_testfiles(ARGS.tests, ARGS.extra_assignments)):
        filesuites = get_testsuites_from_file(path_and_name)
        for suite in filesuites:
            for case in suite:
                if not isinstance(case, ExamTestCase):
                    # Plain TestCase instances lack assignment and fail_msg.
                    if RESULT_CLASS is not ExamTestResultExam:
                        RESULT_CLASS = unittest.TextTestResult
                    continue
                case.USER_TAGS = ARGS.tags
                case.SHOW_TAGS = ARGS.show_tags
                if isinstance(case, ExamTestCaseExam):
                    RESULT_CLASS = ExamTestResultExam
            all_suites.addTest(suite)
    return all_suites


def run_testcases(suite, ARGS):
    """
    Run testsuit.
    """
    runner = unittest.TextTestRunner(
        resultclass=RESULT_CLASS,
        verbosity=2,
        failfast=not ARGS.failslow,
        descriptions=False,
    )

    try:
        results = runner.run(suite)
    except Exception as e:
        raise ContactError() from e

    return results


def main():
    """
    Start point of program.
    """
    ARGS = parse()

    if ARGS.sentry:
        sentry.activate_sentry(
            ARGS.sentry_url,
            ARGS.sentry_release,
            ARGS.sentry_sample_rate,
            ARGS.sentry_user,
            ARGS.tests,
        )

    suite = build_testsuite(ARGS)
    results = run_testcases(suite, ARGS)
    if isinstance(results, ExamTestResult):
        results.exit_with_result()
    else:
        sys.exit(not results.wasSuccessful())


if __name__ == "__main__":
    main()
