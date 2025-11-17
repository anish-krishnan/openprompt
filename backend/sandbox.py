"""Code execution sandbox for testing generated code."""

from models import TestCase, TestResult


def execute_code(code: str, test_cases: list[TestCase]) -> list[TestResult]:
    """
    Execute generated code against test cases in a sandboxed environment.

    Args:
        code: The generated Python code containing a 'solve' function
        test_cases: List of test cases to run

    Returns:
        List of test results

    TODO: Implement actual sandbox execution:
        1. Write code to temporary file
        2. Execute with subprocess, timeout=5 seconds
        3. Capture stdout for result
        4. Resource limits: 128MB memory
        5. Clean up temp files
    """
    # Placeholder implementation
    results = []
    for test_case in test_cases:
        results.append(TestResult(
            input=test_case.input,
            expected=test_case.expected_output,
            actual="",  # TODO: Get actual output from code execution
            passed=False  # TODO: Compare actual vs expected
        ))
    return results
