"""Code execution sandbox for testing generated code."""

import logging
import subprocess
import sys
import tempfile
from pathlib import Path

from models import TestCase, TestResult
from settings import settings

logger = logging.getLogger(__name__)

# Try to import resource module at module level
try:
    import resource
    HAS_RESOURCE = True
except ImportError:
    HAS_RESOURCE = False


def limit_memory():
    """
    Limit memory usage to 128MB for the subprocess.

    Only works on Unix/macOS systems with resource module available.
    This function is called in the child process via preexec_fn.
    """
    if HAS_RESOURCE:
        try:
            # Set memory limit to 128MB
            memory_limit = 128 * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (memory_limit, memory_limit))
        except Exception:
            # Silently ignore errors in child process
            pass


def execute_code(code: str, test_cases: list[TestCase]) -> list[TestResult]:
    """
    Execute generated code against test cases in a sandboxed environment.

    Args:
        code: The generated Python code containing a 'solve' function
        test_cases: List of test cases to run

    Returns:
        List of test results with actual outputs and pass/fail status
    """
    results = []

    # Use temporary directory for isolation and auto-cleanup
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        submission_file = temp_path / "submission.py"

        # Write the generated code to a file
        try:
            submission_file.write_text(code)
        except Exception as e:
            logger.error(f"Failed to write submission file: {e}")
            # Return failed results for all test cases
            return [
                TestResult(
                    input=tc.input,
                    expected=tc.expected_output,
                    actual=f"Failed to write code to file: {e}",
                    passed=False,
                    error_type="exception"
                )
                for tc in test_cases
            ]

        # Run each test case
        for test_case in test_cases:
            result = _run_test_case(temp_path, test_case)
            results.append(result)

    return results


def _run_test_case(temp_path: Path, test_case: TestCase) -> TestResult:
    """
    Run a single test case.

    Args:
        temp_path: Path to temporary directory containing submission.py
        test_case: Test case to run

    Returns:
        TestResult with actual output and pass/fail status
    """
    # Create test runner script
    runner_script = temp_path / "test_runner.py"
    runner_code = f"""from submission import solve
print(solve({test_case.input!r}), end="")
"""

    try:
        runner_script.write_text(runner_code)
    except Exception as e:
        logger.error(f"Failed to write test runner: {e}")
        return TestResult(
            input=test_case.input,
            expected=test_case.expected_output,
            actual=f"Failed to create test runner: {e}",
            passed=False,
            error_type="exception"
        )

    # Execute the test
    try:
        # Determine if we can use preexec_fn (Unix/macOS with resource module)
        preexec_fn = None
        if sys.platform != "win32" and HAS_RESOURCE:
            preexec_fn = limit_memory

        result = subprocess.run(
            [sys.executable, str(runner_script)],
            cwd=str(temp_path),
            capture_output=True,
            text=True,
            timeout=settings.code_timeout,
            preexec_fn=preexec_fn
        )

        # Check for syntax or runtime errors
        if result.returncode != 0:
            stderr = result.stderr.strip()

            # Check if it's a syntax error
            if "SyntaxError" in stderr:
                logger.debug(f"Syntax error in generated code: {stderr}")
                return TestResult(
                    input=test_case.input,
                    expected=test_case.expected_output,
                    actual=stderr[:200],  # Limit error message length
                    passed=False,
                    error_type="syntax"
                )

            # Runtime exception
            logger.debug(f"Runtime exception: {stderr}")
            return TestResult(
                input=test_case.input,
                expected=test_case.expected_output,
                actual=stderr[:200],  # Limit error message length
                passed=False,
                error_type="exception"
            )

        # Success - compare output
        actual_output = result.stdout
        passed = actual_output == test_case.expected_output

        logger.debug(f"Test case result: expected={test_case.expected_output!r}, actual={actual_output!r}, passed={passed}")

        return TestResult(
            input=test_case.input,
            expected=test_case.expected_output,
            actual=actual_output,
            passed=passed,
            error_type=None
        )

    except subprocess.TimeoutExpired:
        logger.debug(f"Test case timed out after {settings.code_timeout}s")
        return TestResult(
            input=test_case.input,
            expected=test_case.expected_output,
            actual="TIMEOUT",
            passed=False,
            error_type="timeout"
        )

    except Exception as e:
        logger.error(f"Unexpected error during test execution: {e}")
        return TestResult(
            input=test_case.input,
            expected=test_case.expected_output,
            actual=f"Execution error: {str(e)[:200]}",
            passed=False,
            error_type="exception"
        )
