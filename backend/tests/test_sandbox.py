"""Tests for sandbox code execution."""

import pytest
from models import TestCase
from sandbox import execute_code


class TestSandboxExecution:
    """Test suite for sandbox code execution."""

    def test_successful_execution_all_pass(self, working_code, sample_test_cases):
        """Test successful execution with all tests passing."""
        results = execute_code(working_code, sample_test_cases)

        assert len(results) == 3
        assert all(result.passed for result in results)
        assert all(result.error_type is None for result in results)

        # Check specific outputs
        assert results[0].actual == "olleh dlrow"
        assert results[1].actual == "nohtyP gnimmargorP"
        assert results[2].actual == "a b c"

    def test_successful_execution_some_fail(self, sample_test_cases):
        """Test successful execution with some tests failing."""
        # Code that reverses the entire string instead of each word
        wrong_code = """def solve(input_str):
    return input_str[::-1]
"""
        results = execute_code(wrong_code, sample_test_cases)

        assert len(results) == 3
        # Should fail all tests (wrong behavior)
        assert not results[0].passed
        assert results[0].actual == "dlrow olleh"  # Wrong! Should be "olleh dlrow"
        assert results[0].error_type is None  # No error, just wrong output

    def test_syntax_error_detection(self, syntax_error_code, sample_test_cases):
        """Test that syntax errors are properly detected."""
        results = execute_code(syntax_error_code, sample_test_cases)

        assert len(results) == 3
        # All tests should fail with syntax error
        for result in results:
            assert not result.passed
            assert result.error_type == "syntax"
            # Error messages are truncated to 200 chars, so just check it's not empty
            assert len(result.actual) > 0

    def test_runtime_exception_handling(self, runtime_error_code, sample_test_cases):
        """Test that runtime exceptions are properly handled."""
        results = execute_code(runtime_error_code, sample_test_cases)

        assert len(results) == 3
        # All tests should fail with exception
        for result in results:
            assert not result.passed
            assert result.error_type == "exception"
            # Error messages are truncated to 200 chars, so just check it's not empty
            assert len(result.actual) > 0

    def test_timeout_behavior(self, infinite_loop_code):
        """Test that code execution times out appropriately."""
        # Use a single test case for timeout testing
        test_cases = [TestCase(input="test", expected_output="test")]

        results = execute_code(infinite_loop_code, test_cases)

        assert len(results) == 1
        assert not results[0].passed
        assert results[0].error_type == "timeout"
        assert results[0].actual == "TIMEOUT"

    def test_exact_string_comparison(self, sample_test_cases):
        """Test that output comparison is exact (not fuzzy)."""
        # Code that adds extra whitespace
        whitespace_code = """def solve(input_str):
    return ' '.join(word[::-1] for word in input_str.split()) + ' '
"""
        results = execute_code(whitespace_code, sample_test_cases)

        # Should fail due to trailing space
        assert not results[0].passed
        assert results[0].actual == "olleh dlrow "  # Has trailing space
        assert results[0].expected == "olleh dlrow"  # No trailing space

    def test_empty_output(self, sample_test_cases):
        """Test handling of code that produces no output."""
        empty_code = """def solve(input_str):
    pass
"""
        results = execute_code(empty_code, sample_test_cases)

        assert len(results) == 3
        for result in results:
            assert not result.passed
            assert result.actual == "None"  # Python prints None for implicit return

    def test_correct_input_passed_to_function(self):
        """Test that the correct input is passed to the solve function."""
        # Code that just returns the input
        echo_code = """def solve(input_str):
    return input_str
"""
        test_cases = [TestCase(input="test input", expected_output="test input")]
        results = execute_code(echo_code, test_cases)

        assert results[0].passed
        assert results[0].actual == "test input"
