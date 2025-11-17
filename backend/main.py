"""FastAPI backend for OpenPrompt - Prompt Engineering Training App."""

import json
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

app = FastAPI(title="OpenPrompt API", version="0.1.0")

# Configure CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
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
        HTTPException: 404 if challenge not found

    TODO: Implement LLM integration:
        1. Send prompt to Ollama API (http://localhost:11434/api/generate)
        2. Extract Python code from LLM response
        3. Pass code to sandbox for execution
    """
    if challenge_id not in challenges_data:
        raise HTTPException(
            status_code=404,
            detail=f"Challenge '{challenge_id}' not found"
        )

    challenge = Challenge(**challenges_data[challenge_id])

    # TODO: Call LLM to generate code from request.prompt
    # For now, return placeholder response
    generated_code = "# TODO: LLM-generated code will appear here\ndef solve(input_str):\n    pass"

    # TODO: Execute the generated code in sandbox
    # For now, use the stub implementation
    test_results = execute_code(generated_code, challenge.test_cases)

    return SubmitResponse(
        generated_code=generated_code,
        test_results=test_results
    )
