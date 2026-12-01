# Multi-Agent Software Development Workflow

A Phase 1 MVP for turning a user story into an approved plan, generated code, an isolated test report, and human-reviewed refinements. The implementation follows the supplied proposal's repository structure and suggested stack: FastAPI, LangGraph, React, PostgreSQL, and Docker.

## What is included

- User story submission with project name, requested stack, and constraints.
- Planner Agent returns a validated plan: requirements, architecture, data model, API design, file tree, tasks, testing strategy, edge cases, and acceptance criteria.
- Human plan approval checkpoint before coding.
- Coding Agent writes bounded files into a per-workflow generated workspace.
- Docker test runner uses no network, read-only project files, read-only root filesystem, and resource limits. Generated code is never run directly by the API host.
- Human review with approve, request changes, reject, or revise plan; review feedback is fed into a bounded refinement loop.
- PostgreSQL workflow persistence and timestamped state/event history.
- Dashboard for progress, plans, review history, and generated-source preview.
- Benchmark metric calculator for the proposal's research targets.

## Run with Docker Compose

1. Copy `.env.example` to `.env` and set `GROQ_API_KEY` to your Groq API key. The default model is `openai/gpt-oss-20b`; change `LLM_MODEL` if you use another model available to your Groq account. Keep `.env` private.
2. Build the isolated test image once from the project root:

   ```bash
   docker build -t multi-agent-workflow-sandbox:latest -f sandbox/Dockerfile .
   ```

3. Start the app:

   ```bash
   docker compose up --build
   ```

4. Open the dashboard at [http://localhost:5173](http://localhost:5173). FastAPI docs are at [http://localhost:8000/docs](http://localhost:8000/docs).

The sandbox runner only works when the Docker CLI and a Docker daemon are available to the backend process. The supplied Compose setup deliberately does not mount the host Docker socket into the API container. For sandboxed test execution, run the API in a trusted local environment with Docker access or connect a separately secured sandbox service. If Docker is unavailable, the workflow clearly records that isolated execution was skipped and never falls back to running generated code on the host.

## Run services locally

```bash
# Terminal 1: PostgreSQL (or set DATABASE_URL to your instance)
docker compose up db

# Terminal 2: backend
cd backend
python -m venv .venv
# activate the virtual environment, then:
pip install -r ../requirements.txt
uvicorn main:app --reload --port 8000

# Terminal 3: frontend
cd frontend
npm install
npm run dev
```

Set `GROQ_API_KEY`, `LLM_MODEL`, and `DATABASE_URL` in the environment or root `.env`. The LLM integration uses Groq's OpenAI-compatible `/chat/completions` endpoint and JSON output mode.

## Tests and quality tools

Tests are organized in `tests/unit`, `tests/integration`, and `tests/workflow`. Run them from the repository root with `pytest`. Ruff is used for Python formatting/linting; the frontend uses TypeScript and Vite.

## Main API routes

- `POST /api/workflows` � create a story.
- `POST /api/workflows/{id}/plan` � generate or revise a plan.
- `POST /api/workflows/{id}/plan-decision` � approve, request changes, or reject the plan.
- `POST /api/workflows/{id}/implement` � implement an approved plan and attempt isolated tests.
- `POST /api/workflows/{id}/review` � approve, request refinements, reject, or request plan revision.
- `GET /api/workflows/{id}/files` and `/files/{path}` � inspect generated source files.
- `GET /api/workflows/{id}` � inspect workflow state, events, and review history.

## Scope and limitations

This is the proposal's Phase 1 MVP. It does not create Git branches, open pull requests, merge code, provide multi-user authentication, support inline diff comments, or run a benchmark campaign. The UI is intended for a trusted local workspace and should not be exposed publicly without authentication and a secured sandbox service. Benchmark targets (79% plan success, 85% plan implementation accuracy, 59% merge rate) are research goals, not measured results.
