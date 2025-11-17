# Technical Design Document: Prompt Engineering Training App (MVP)

## 1. Executive Summary

A web application that teaches prompt engineering by challenging users to write prompts that make an LLM generate working Python code. Users see test cases and must craft prompts to generate code that passes those tests.

**MVP Scope**: Submit prompt → LLM writes code → Backend tests code → Show results

## 2. System Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Next.js App   │────▶│ FastAPI Backend │────▶│ challenges.json │
│   (Frontend)    │◀────│                 │◀────│                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                 │
                         ┌───────┴────────┐
                         ▼                ▼
                  ┌─────────────┐  ┌──────────────┐
                  │   Ollama    │  │   Sandbox    │
                  │   (LLM)     │  │  (subprocess)│
                  └─────────────┘  └──────────────┘
```

## 3. Data Model

### Challenge Structure (challenges.json)
```json
{
  "challenges": [
    {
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
  ]
}
```

### Attempt Log Structure (attempts.json)
```json
{
  "attempts": [
    {
      "timestamp": "2024-01-01T12:00:00Z",
      "challenge_id": "reverse_words",
      "prompt": "user's prompt text",
      "generated_code": "def solve(input_str):\n    ...",
      "test_results": [
        {"passed": true},
        {"passed": true},
        {"passed": false}
      ]
    }
  ]
}
```

## 4. API Specification

### GET /api/challenges
Returns list of all challenges
```
Response:
[
  {
    "id": "reverse_words",
    "title": "Word Transformer"
  }
]
```

### GET /api/challenges/{challenge_id}
Returns challenge details with test cases
```
Response:
{
  "id": "reverse_words",
  "title": "Word Transformer",
  "description": "Figure out what this function should do from the test cases",
  "test_cases": [
    {
      "input": "hello world",
      "expected_output": "olleh dlrow"
    }
  ]
}
```

### POST /api/challenges/{challenge_id}/submit
Submit a prompt for code generation and testing
```
Request:
{
  "prompt": "Write a function that reverses each word..."
}

Response:
{
  "generated_code": "def solve(input_str):\n    return ' '.join(word[::-1] for word in input_str.split())",
  "test_results": [
    {
      "input": "hello world",
      "expected": "olleh dlrow",
      "actual": "olleh dlrow",
      "passed": true
    }
  ]
}
```

## 5. Backend Implementation

### LLM Integration

**Ollama Setup**:
- Install: `curl -fsSL https://ollama.ai/install.sh | sh`
- Pull model: `ollama pull codellama:7b`
- API endpoint: `http://localhost:11434/api/generate`

**Prompt Template**:
```
System: You are a Python code generator. Write only a function called 'solve' that takes one parameter and returns a result. Output only the function code, no explanations.

User: {user_prompt}
```

**Code Extraction**:
1. Extract text between first ```python and ``` markers
2. If no markers, look for "def solve" and extract until end of function
3. If still nothing found, return error: "Could not extract valid Python code"

### Code Sandbox

**Execution Strategy**:
- Write generated code to temporary file
- Execute with subprocess, timeout=5 seconds
- Capture stdout for result
- Resource limits: 128MB memory

**Test Execution Flow**:
```
For each test case:
  1. Create test script with generated code + test input
  2. Run: python temp_script.py
  3. Compare output with expected
  4. Record pass/fail
```

### Basic Anti-Cheat
- Reject prompts containing exact expected outputs
- Example: Prompt "return 'olleh dlrow'" → Rejected
- Simple string matching only

## 6. Frontend Components

### Challenge Page Layout
```
┌────────────────────────────────────┐
│ Challenge: Word Transformer         │
├────────────────────────────────────┤
│ Figure out what this function       │
│ should do from the test cases       │
├────────────────────────────────────┤
│ Test Cases:                         │
│ Input: "hello world"                │
│ Output: "olleh dlrow"               │
│                                     │
│ Input: "Python Programming"         │
│ Output: "nohtyP gnimmargorP"        │
├────────────────────────────────────┤
│ Your Prompt:                        │
│ ┌──────────────────────────────┐   │
│ │                              │   │
│ │ [Text area for prompt]       │   │
│ │                              │   │
│ └──────────────────────────────┘   │
│                                     │
│ [Submit] button                     │
├────────────────────────────────────┤
│ Results (after submission):         │
│ ✓ Test 1: Passed                    │
│ ✓ Test 2: Passed                    │
│ ✗ Test 3: Failed                    │
│                                     │
│ Generated Code:                     │
│ [Show generated code here]          │
└────────────────────────────────────┘
```

## 7. File Structure

```
project/
├── frontend/
│   ├── pages/
│   │   ├── index.js          # Challenge list
│   │   └── challenge/[id].js # Challenge page
│   └── package.json
├── backend/
│   ├── main.py               # FastAPI app
│   ├── llm.py                # Ollama integration
│   ├── sandbox.py            # Code execution
│   ├── challenges.json       # Challenge data
│   └── requirements.txt
└── README.md
```

## 8. Environment Configuration

```bash
# .env file
OLLAMA_HOST=http://localhost:11434
MODEL_NAME=codellama:7b
MAX_PROMPT_LENGTH=1000
CODE_TIMEOUT=5
```

## 9. Development Steps

### Week 1: Core Functionality
1. Set up FastAPI server with basic endpoints
2. Install and configure Ollama with CodeLlama
3. Implement code extraction from LLM output
4. Build subprocess sandbox for code execution
5. Create challenges.json with 5 sample challenges
6. Test end-to-end flow with curl/Postman

### Week 2: Frontend
1. Create Next.js app with two pages
2. Build challenge list page
3. Build challenge detail page with prompt input
4. Display test results after submission
5. Show generated code
6. Basic styling with Tailwind

## 10. Sample Implementation Notes

### FastAPI Main Structure
- Single file main.py (~200 lines)
- Three endpoints
- Load challenges from JSON on startup
- Simple in-memory attempt logging

### LLM Communication
- HTTP POST to Ollama API
- Parse JSON response
- Extract code using regex/string parsing
- Handle timeouts and errors

### Sandbox Execution
- Use Python's subprocess.run()
- Set timeout and memory limits
- Capture stdout/stderr
- Clean up temp files

## 11. Testing Strategy

### Manual Testing Checklist
- [ ] Can list all challenges
- [ ] Can view challenge with test cases
- [ ] Can submit prompt
- [ ] LLM generates code
- [ ] Code executes in sandbox
- [ ] Results show correctly
- [ ] Anti-cheat blocks obvious cheating
- [ ] Handles LLM failures gracefully
- [ ] Handles sandbox timeouts

## 12. Known Limitations (Acceptable for MVP)

- No user accounts
- No progress tracking
- No scoring system
- All test cases visible
- Simple anti-cheat only
- Single model only
- No prompt history UI (just JSON log)
- No concurrent request handling optimization

## 13. Success Criteria

The MVP is successful if:
1. User can see a challenge with test cases
2. User can write and submit a prompt
3. System generates code via LLM
4. System tests the code safely
5. User sees which tests passed/failed
6. The entire flow works reliably

---

*This document defines only the MVP. Features like authentication, scoring, hidden tests, hints, and leaderboards are explicitly excluded and will be considered for future phases.*