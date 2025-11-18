"""Pydantic models for the OpenPrompt API."""

from pydantic import BaseModel


class TestCase(BaseModel):
    """A single test case with input and expected output."""
    input: str
    expected_output: str


class Challenge(BaseModel):
    """A challenge with test cases."""
    id: str
    title: str
    description: str
    test_cases: list[TestCase]


class ChallengeListItem(BaseModel):
    """Minimal challenge info for list view."""
    id: str
    title: str


class SubmitRequest(BaseModel):
    """Request body for submitting a prompt."""
    prompt: str


class TestResult(BaseModel):
    """Result of running a single test case."""
    input: str
    expected: str
    actual: str
    passed: bool
    error_type: str | None = None  # "syntax", "exception", "timeout", or None


class SubmitResponse(BaseModel):
    """Response after submitting a prompt."""
    generated_code: str
    test_results: list[TestResult]
