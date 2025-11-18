"""Tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from main import app
from llm import LLMError


@pytest.fixture
def client():
    """FastAPI test client."""
    # Use context manager to trigger startup/shutdown events
    with TestClient(app) as client:
        yield client


class TestChallengesEndpoints:
    """Test suite for challenge-related endpoints."""

    def test_get_challenges_list(self, client):
        """Test GET /api/challenges returns list of challenges."""
        response = client.get("/api/challenges")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        # Check structure of first challenge
        assert "id" in data[0]
        assert "title" in data[0]
        assert data[0]["id"] == "reverse_words"

    def test_get_challenge_by_id(self, client):
        """Test GET /api/challenges/{id} returns challenge details."""
        response = client.get("/api/challenges/reverse_words")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "reverse_words"
        assert data["title"] == "Word Transformer"
        assert "description" in data
        assert "test_cases" in data
        assert len(data["test_cases"]) > 0
        # Check test case structure
        assert "input" in data["test_cases"][0]
        assert "expected_output" in data["test_cases"][0]

    def test_get_challenge_not_found(self, client):
        """Test GET /api/challenges/{id} with invalid ID returns 404."""
        response = client.get("/api/challenges/nonexistent")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_root_endpoint(self, client):
        """Test GET / returns health check."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


class TestSubmitEndpoint:
    """Test suite for prompt submission endpoint."""

    def test_submit_prompt_success(self, client, mocker):
        """Test successful prompt submission with mocked LLM and sandbox."""
        # Mock LLM to return working code (async function)
        async def mock_generate_code(prompt):
            return "def solve(x):\n    return x"

        mocker.patch("main.generate_code", side_effect=mock_generate_code)

        # Mock sandbox to return passing tests
        from models import TestResult
        mock_results = [
            TestResult(
                input="test",
                expected="test",
                actual="test",
                passed=True,
                error_type=None
            )
        ]
        mocker.patch("main.execute_code", return_value=mock_results)

        response = client.post(
            "/api/challenges/reverse_words/submit",
            json={"prompt": "Write a function that returns the input"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "generated_code" in data
        assert "test_results" in data
        assert data["generated_code"] == "def solve(x):\n    return x"

    def test_submit_prompt_llm_error(self, client, mocker):
        """Test prompt submission when LLM fails."""
        # Mock LLM to raise error (async function)
        async def mock_generate_code_error(prompt):
            raise LLMError("LLM service unavailable. Please try again.")

        mocker.patch("main.generate_code", side_effect=mock_generate_code_error)

        response = client.post(
            "/api/challenges/reverse_words/submit",
            json={"prompt": "test prompt"}
        )

        assert response.status_code == 500
        assert "LLM service unavailable" in response.json()["detail"]

    def test_submit_prompt_invalid_challenge(self, client):
        """Test prompt submission with invalid challenge ID."""
        response = client.post(
            "/api/challenges/nonexistent/submit",
            json={"prompt": "test prompt"}
        )

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_submit_prompt_missing_prompt(self, client):
        """Test prompt submission with missing prompt field."""
        response = client.post(
            "/api/challenges/reverse_words/submit",
            json={}
        )

        assert response.status_code == 422  # Validation error

    def test_submit_prompt_empty_prompt(self, client, mocker):
        """Test prompt submission with empty prompt."""
        # Mock LLM and sandbox to allow empty prompt
        async def mock_generate_code(prompt):
            return "def solve(x):\n    pass"

        mocker.patch("main.generate_code", side_effect=mock_generate_code)

        from models import TestResult
        mock_results = [TestResult(input="test", expected="test", actual="None", passed=False, error_type=None)]
        mocker.patch("main.execute_code", return_value=mock_results)

        response = client.post(
            "/api/challenges/reverse_words/submit",
            json={"prompt": ""}
        )

        # Should accept empty prompt (backend processes it)
        assert response.status_code == 200
