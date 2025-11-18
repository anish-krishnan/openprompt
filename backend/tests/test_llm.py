"""Tests for LLM integration (all mocked)."""

import pytest
import httpx
from llm import extract_code, generate_code, LLMError


class TestCodeExtraction:
    """Test suite for code extraction logic."""

    def test_extract_from_python_markers(self):
        """Test extraction from ```python markers."""
        raw_text = """```python
def solve(input_str):
    return input_str[::-1]
```"""
        result = extract_code(raw_text)
        assert result == "def solve(input_str):\n    return input_str[::-1]"

    def test_extract_from_generic_markers(self):
        """Test extraction from generic ``` markers."""
        raw_text = """```
def solve(input_str):
    return input_str[::-1]
```"""
        result = extract_code(raw_text)
        assert result == "def solve(input_str):\n    return input_str[::-1]"

    def test_extract_with_no_markers(self):
        """Test that raw text is returned when no markers found."""
        raw_text = """def solve(input_str):
    return input_str[::-1]"""
        result = extract_code(raw_text)
        assert result == raw_text

    def test_extract_with_explanation_text(self):
        """Test extraction when LLM includes explanation."""
        raw_text = """Here's the solution:

```python
def solve(input_str):
    return input_str[::-1]
```

This function reverses the string."""
        result = extract_code(raw_text)
        assert result == "def solve(input_str):\n    return input_str[::-1]"

    def test_extract_strips_whitespace(self):
        """Test that extracted code has whitespace stripped."""
        raw_text = """```python

def solve(input_str):
    return input_str

```"""
        result = extract_code(raw_text)
        assert result == "def solve(input_str):\n    return input_str"


class TestLLMIntegration:
    """Test suite for LLM API integration (mocked)."""

    @pytest.mark.asyncio
    async def test_successful_code_generation(self, mocker):
        """Test successful code generation from Ollama."""
        # Mock the httpx.AsyncClient.post method
        mock_response = mocker.Mock()
        mock_response.json.return_value = {
            "response": "```python\ndef solve(x):\n    return x\n```"
        }
        mock_response.raise_for_status = mocker.Mock()

        mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

        result = await generate_code("Write a function that returns the input")

        # Verify the request was made
        assert mock_post.called
        # Verify code was extracted
        assert result == "def solve(x):\n    return x"

    @pytest.mark.asyncio
    async def test_connection_error_handling(self, mocker):
        """Test handling of Ollama connection errors."""
        mocker.patch(
            "httpx.AsyncClient.post",
            side_effect=httpx.ConnectError("Connection failed")
        )

        with pytest.raises(LLMError) as exc_info:
            await generate_code("test prompt")

        assert "LLM service unavailable" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_timeout_handling(self, mocker):
        """Test handling of Ollama timeout."""
        mocker.patch(
            "httpx.AsyncClient.post",
            side_effect=httpx.TimeoutException("Request timed out")
        )

        with pytest.raises(LLMError) as exc_info:
            await generate_code("test prompt")

        assert "LLM service unavailable" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_empty_response_handling(self, mocker):
        """Test handling of empty response from Ollama."""
        mock_response = mocker.Mock()
        mock_response.json.return_value = {"response": ""}
        mock_response.raise_for_status = mocker.Mock()

        mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

        with pytest.raises(LLMError) as exc_info:
            await generate_code("test prompt")

        assert "LLM service unavailable" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_http_error_handling(self, mocker):
        """Test handling of HTTP errors from Ollama."""
        mock_response = mocker.Mock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Server error", request=mocker.Mock(), response=mock_response
        )

        mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

        with pytest.raises(LLMError) as exc_info:
            await generate_code("test prompt")

        assert "LLM service unavailable" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_prompt_template_used(self, mocker):
        """Test that the prompt template is correctly applied."""
        mock_response = mocker.Mock()
        mock_response.json.return_value = {"response": "def solve(x):\n    pass"}
        mock_response.raise_for_status = mocker.Mock()

        mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

        await generate_code("reverse the string")

        # Verify the prompt includes the template text
        call_args = mock_post.call_args
        payload = call_args[1]["json"]
        assert "You are a Python code generator" in payload["prompt"]
        assert "reverse the string" in payload["prompt"]
        assert "solve" in payload["prompt"]
