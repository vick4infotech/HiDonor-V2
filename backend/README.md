# HiDonor Backend

FastAPI + PostgreSQL + Redis with a strict, schema-validated LLM pipeline via OpenRouter.

## Install

Create and activate a virtualenv, then install the backend as an editable package
so dependencies from `pyproject.toml` are installed:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
```

If you see `email-validator is not installed`, install it explicitly:

```bash
pip install email-validator
```

## Local run (recommended)

1) Start Postgres + Redis (example with Docker):

```bash
docker run --rm -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=hidonor postgres:16
docker run --rm -p 6379:6379 redis:7
```

2) Configure env:

```bash
cp .env.example .env
# set OPENROUTER_API_KEY for real LLM calls
# or keep MOCK_LLM=true to run without external calls
```

3) Install + run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install .
uvicorn app.main:app --reload
```

Open: http://localhost:8000/docs

## Notes

- In `ENV=dev` the app auto-creates tables on startup for convenience.
  For production, use migrations (Alembic) and disable auto-create.
- LLM stages:
  - NGO parsing -> JSON (Pydantic validated)
  - Donor requirements -> JSON
  - Gap analysis -> JSON
  - Recommendations -> JSON
  - Proposal drafting -> controlled free text
- No secrets are ever returned to the frontend.
