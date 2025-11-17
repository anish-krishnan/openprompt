"""LLM integration using Ollama API for code generation."""

import logging
from typing import Optional

import httpx

from settings import settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Exception raised when LLM service is unavailable or returns an error."""
    pass


PROMPT_TEMPLATE = """You are a Python code generator. Below is a description of the function that you are tasked with writing:
{user_prompt}

Return a single python function definition named `solve`. Do not return any explanations or surrounding text. Return only Python code."""


def extract_code(raw_text: str) -> str:
    """
    Extract Python code from LLM response, removing markdown code block markers.

    Args:
        raw_text: Raw text from LLM that may contain markdown code blocks

    Returns:
        Cleaned Python code with markdown markers removed
    """
    text = raw_text.strip()

    # Try to extract from ```python ... ``` markers
    if "```python" in text:
        start = text.find("```python") + len("```python")
        end = text.find("```", start)
        if end != -1:
            extracted = text[start:end].strip()
            logger.debug("Extracted code from ```python markers")
            return extracted

    # Try to extract from generic ``` ... ``` markers
    if "```" in text:
        start = text.find("```") + 3
        end = text.find("```", start)
        if end != -1:
            extracted = text[start:end].strip()
            logger.debug("Extracted code from ``` markers")
            return extracted

    # No markers found, return as-is
    logger.debug("No code block markers found, returning raw text")
    return text


async def generate_code(user_prompt: str) -> str:
    """
    Generate Python code using Ollama LLM.

    Args:
        user_prompt: The user's prompt describing what the function should do

    Returns:
        Generated Python code as a string

    Raises:
        LLMError: If the LLM service is unavailable or returns an error
    """
    # Format the prompt with the template
    full_prompt = PROMPT_TEMPLATE.format(user_prompt=user_prompt)

    # Prepare the request payload for Ollama API
    payload = {
        "model": settings.model_name,
        "prompt": full_prompt,
        "stream": False,  # Get the complete response at once
    }

    ollama_url = f"{settings.ollama_host}/api/generate"

    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout) as client:
            logger.info(f"Sending request to Ollama: {ollama_url}")
            response = await client.post(ollama_url, json=payload)
            response.raise_for_status()

            data = response.json()
            generated_text = data.get("response", "").strip()

            if not generated_text:
                logger.error("Ollama returned empty response")
                raise LLMError("LLM service unavailable. Please try again.")

            # Extract clean code from the response
            clean_code = extract_code(generated_text)

            logger.info(f"Successfully generated code ({len(clean_code)} chars)")
            return clean_code

    except httpx.TimeoutException as e:
        logger.error(f"Ollama request timed out after {settings.llm_timeout}s: {e}")
        raise LLMError("LLM service unavailable. Please try again.")

    except httpx.ConnectError as e:
        logger.error(f"Failed to connect to Ollama at {ollama_url}: {e}")
        raise LLMError("LLM service unavailable. Please try again.")

    except httpx.HTTPStatusError as e:
        logger.error(f"Ollama returned error status {e.response.status_code}: {e}")
        raise LLMError("LLM service unavailable. Please try again.")

    except Exception as e:
        logger.error(f"Unexpected error during LLM generation: {e}")
        raise LLMError("LLM service unavailable. Please try again.")
