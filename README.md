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

### Network Access (Access from other devices)

To access the application from other devices on your local network:

**Terminal 1 - Backend (bind to all interfaces):**
```bash
cd backend
uv run uvicorn main:app --host 0.0.0.0 --reload
```

**Terminal 2 - Frontend (accessible from network):**
```bash
cd frontend
pnpm dev --hostname 0.0.0.0
```

**Configure backend URL:**
1. Edit `frontend/.env.local`
2. Set `NEXT_PUBLIC_API_URL=http://YOUR_IP:8000`
   - Example: `NEXT_PUBLIC_API_URL=http://192.168.0.232:8000`

Then access from any device on your network:
- Frontend: `http://YOUR_IP:3000`
- Backend API: `http://YOUR_IP:8000`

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
- ✅ FastAPI backend with all API endpoints
- ✅ LLM integration with Ollama (CodeLlama)
- ✅ Code extraction from LLM responses
- ✅ Code execution sandbox with timeout and memory limits
- ✅ Challenge data structure and sample challenge
- ✅ Next.js frontend with App Router
- ✅ Challenge list and detail pages
- ✅ Prompt submission with real-time results
- ✅ Python syntax highlighting for generated code
- ✅ Comprehensive test suite (28 tests)
- ✅ Network access configuration
- ✅ API integration between frontend and backend
- ✅ Tailwind CSS styling

### TODO
- ⏳ Anti-cheat logic
- ⏳ Attempt logging
- ⏳ Additional challenges

## Testing

Run the test suite:
```bash
cd backend
uv run pytest tests/ -v
```

All 28 tests should pass, covering:
- Sandbox code execution (8 tests)
- LLM integration with mocked Ollama (11 tests)
- API endpoints (9 tests)
