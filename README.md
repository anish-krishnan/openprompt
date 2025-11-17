# OpenPrompt - Prompt Engineering Training App

A web application that teaches prompt engineering by challenging users to write prompts that make an LLM generate working Python code.

## Project Structure

```
openprompt/
├── backend/              # FastAPI backend service
│   ├── main.py          # API endpoints
│   ├── models.py        # Pydantic data models
│   ├── sandbox.py       # Code execution (stub)
│   ├── challenges.json  # Challenge data
│   └── pyproject.toml   # Python dependencies
│
└── frontend/            # Next.js frontend application
    ├── app/            # Next.js App Router pages
    ├── components/     # React components
    ├── lib/           # API client
    ├── types/         # TypeScript types
    └── package.json   # Node dependencies
```

## Quick Start

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies with uv:
   ```bash
   uv sync
   ```

3. Start the FastAPI server:
   ```bash
   uv run uvicorn main:app --reload
   ```

   The API will be available at http://localhost:8000
   - Interactive API docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies with pnpm:
   ```bash
   pnpm install
   ```

3. Start the development server:
   ```bash
   pnpm dev
   ```

   The application will be available at http://localhost:3000

## Development

### Running Both Services

You'll need two terminal windows:

**Terminal 1 - Backend:**
```bash
cd backend
uv run uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
pnpm dev
```

### Technology Stack

**Backend:**
- Python 3.13
- FastAPI - Web framework
- Pydantic - Data validation
- uv - Package management

**Frontend:**
- Next.js 15 (App Router)
- React 19
- TypeScript
- Tailwind CSS
- pnpm - Package management

## API Endpoints

- `GET /api/challenges` - List all challenges
- `GET /api/challenges/{id}` - Get challenge details
- `POST /api/challenges/{id}/submit` - Submit a prompt for code generation

## Current Status

### Completed
- ✅ FastAPI backend skeleton with all endpoints
- ✅ Challenge data structure and sample challenge
- ✅ Next.js frontend with App Router
- ✅ Challenge list page
- ✅ Challenge detail page with prompt submission
- ✅ API integration between frontend and backend
- ✅ Tailwind CSS styling

### TODO
- ⏳ LLM integration (Ollama)
- ⏳ Code sandbox execution
- ⏳ Anti-cheat logic
- ⏳ Attempt logging

## Next Steps

1. Install and configure Ollama with CodeLlama model
2. Implement LLM integration in the backend
3. Implement code execution sandbox
4. Add more challenges to challenges.json
