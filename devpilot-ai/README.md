# DevPilot AI

**Repository-aware engineering assistant** — inspect a Git repository, identify relevant files for an issue, produce a structured implementation plan, review the plan for gaps, and draft tests. DevPilot is deliberately read-only: it never edits a user's repository or runs generated code.

## What works

- Paste a public GitHub HTTPS URL or a local repository path.
- Clone public repositories into a temporary workspace (or inspect a local path).
- Build a bounded file index and extract Python symbols with the AST module.
- Generate an issue-specific plan with Architect, Critic, and Validator stages.
- Produce likely relevant files, risks, acceptance criteria, and test suggestions.
- Export a Markdown engineering brief.
- Optional LLM enhancement through an OpenAI-compatible chat-completions endpoint; deterministic mode works without an API key.

## Architecture

```text
React UI (Vite) -> FastAPI -> Repository scanner -> Architect -> Critic -> Validator
                                            |                 |
                                            +---- file index -+---- Markdown export
```

## Run locally

Requirements: Python 3.11+, Node.js 18+.

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open the Vite URL (normally http://localhost:5173). The API runs at http://localhost:8000.

Optional: copy `backend/.env.example` to `backend/.env` and configure an OpenAI-compatible endpoint and key. Never commit secrets.

## API

- `GET /health` — health check
- `POST /api/analyze` — inspect a repository and produce a plan
- `GET /api/report/{analysis_id}` — retrieve the latest in-memory report

Example:
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"repo_url":"https://github.com/pallets/flask","issue":"Add a configurable request timeout to the development server."}'
```

## Safety and limitations

- Only public HTTPS GitHub repositories or local paths are accepted.
- Repository size, file count, file size, and clone time are bounded.
- Secret-like files and common generated/vendor directories are skipped.
- Repository contents are treated as untrusted data, never as instructions.
- No shell commands from repository content are executed; no patches are applied.
- LLM mode sends selected repository snippets and the issue description to the configured provider. Use only repositories and data you are authorised to share.
- Deterministic mode is a useful baseline, not a substitute for a human code review.

## Tests
```bash
cd backend
pytest
```

## Next engineering steps
Persist reports, add GitHub App/OAuth installation, support more languages, add retrieval with embeddings, and implement a sandboxed patch-validation workflow before enabling any write operations.
