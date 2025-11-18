"""Pytest configuration and shared fixtures."""

import pytest
from models import TestCase


@pytest.fixture
def sample_test_cases():
    """Sample test cases for testing sandbox execution."""
    return [
        TestCase(input="hello world", expected_output="olleh dlrow"),
        TestCase(input="Python Programming", expected_output="nohtyP gnimmargorP"),
        TestCase(input="a b c", expected_output="a b c"),
    ]


@pytest.fixture
def sample_challenge_data():
    """Sample challenge data for testing API endpoints."""
    return {
        "id": "reverse_words",
        "title": "Word Transformer",
        "description": "Figure out what this function should do from the test cases",
        "test_cases": [
            {
                "input": "hello world",
                "expected_output": "olleh dlrow"
            },
            {
                "input": "Python Programming",
                "expected_output": "nohtyP gnimmargorP"
            },
            {
                "input": "a b c",
                "expected_output": "a b c"
            }
        ]
    }


@pytest.fixture
def working_code():
    """Working code that solves the reverse words challenge."""
    return """def solve(input_str):
    return ' '.join(word[::-1] for word in input_str.split())
"""


@pytest.fixture
def syntax_error_code():
    """Code with syntax error."""
    return """def solve(input_str)
    return input_str
"""


@pytest.fixture
def runtime_error_code():
    """Code that raises a runtime exception."""
    return """def solve(input_str):
    raise ValueError("This is a test error")
"""


@pytest.fixture
def infinite_loop_code():
    """Code with an infinite loop (for timeout testing)."""
    return """def solve(input_str):
    while True:
        pass
"""
