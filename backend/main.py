"""FastAPI backend for OpenPrompt - Prompt Engineering Training App."""

import json
import logging
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import (
    Challenge,
    ChallengeListItem,
    SubmitRequest,
    SubmitResponse,
    TestResult,
)
from sandbox import execute_code
from llm import generate_code, LLMError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="OpenPrompt API", version="0.1.0")

# Configure CORS for Next.js frontend
# Allow all origins for local network access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load challenges from JSON file on startup
CHALLENGES_FILE = Path(__file__).parent / "challenges.json"
challenges_data: dict[str, Any] = {}


@app.on_event("startup")
async def load_challenges():
    """Load challenges from JSON file into memory."""
    global challenges_data
    with open(CHALLENGES_FILE, "r") as f:
        data = json.load(f)
        # Create a lookup dictionary by challenge ID
        challenges_data = {
            challenge["id"]: challenge
            for challenge in data["challenges"]
        }


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "OpenPrompt API is running"}


@app.get("/api/challenges", response_model=list[ChallengeListItem])
async def list_challenges():
    """
    Get list of all challenges (id and title only).

    Returns:
        List of challenges with minimal info for listing view
    """
    return [
        ChallengeListItem(id=challenge["id"], title=challenge["title"])
        for challenge in challenges_data.values()
    ]


@app.get("/api/challenges/{challenge_id}", response_model=Challenge)
async def get_challenge(challenge_id: str):
    """
    Get full challenge details including test cases.

    Args:
        challenge_id: The unique identifier for the challenge

    Returns:
        Complete challenge data with test cases

    Raises:
        HTTPException: 404 if challenge not found
    """
    if challenge_id not in challenges_data:
        raise HTTPException(
            status_code=404,
            detail=f"Challenge '{challenge_id}' not found"
        )

    return Challenge(**challenges_data[challenge_id])


@app.post("/api/challenges/{challenge_id}/submit", response_model=SubmitResponse)
async def submit_prompt(challenge_id: str, request: SubmitRequest):
    """
    Submit a prompt for code generation and testing.

    Args:
        challenge_id: The unique identifier for the challenge
        request: Contains the user's prompt

    Returns:
        Generated code and test results

    Raises:
        HTTPException: 404 if challenge not found, 500 if LLM error
    """
    if challenge_id not in challenges_data:
        raise HTTPException(
            status_code=404,
            detail=f"Challenge '{challenge_id}' not found"
        )

    challenge = Challenge(**challenges_data[challenge_id])

    # Generate code using LLM
    try:
        logger.info(f"Generating code for challenge '{challenge_id}'")
        generated_code = await generate_code(request.prompt)
        logger.info("Code generation successful")
    except LLMError as e:
        logger.error(f"LLM error: {e}")
        raise HTTPException(
            status_code=500,
            detail="LLM service unavailable. Please try again."
        )

    # TODO: Execute the generated code in sandbox
    # For now, use the stub implementation that returns empty results
    test_results = execute_code(generated_code, challenge.test_cases)

    return SubmitResponse(
        generated_code=generated_code,
        test_results=test_results
    )
