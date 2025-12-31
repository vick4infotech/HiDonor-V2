# HiDonor (Full Stack)

HiDonor helps NGOs discover donors, analyze requirements, run structured gap analysis, and generate donor-specific proposal letters.

## Stack

- Frontend: Next.js 14 (App Router), TypeScript (strict), Tailwind, Zod, TanStack Query
- Backend: FastAPI (Python 3.12), Pydantic v2, SQLAlchemy 2 (async), Postgres, Redis
- LLM: OpenRouter (backend-only), strict schema validation

## Quick start (local)

### 1) Start Postgres + Redis

```bash
docker run --rm -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=hidonor postgres:16
docker run --rm -p 6379:6379 redis:7
```

### 2) Backend

```bash
cd backend
cp .env.example .env
# set OPENROUTER_API_KEY for real calls OR keep MOCK_LLM=true
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install .
uvicorn app.main:app --reload
```

### 3) Frontend

```bash
cd ../frontend
npm install
cp .env.example .env.local
npm run dev
```

Open: http://localhost:3000

## Security notes

- Passwords are hashed with bcrypt.
- JWT access tokens + refresh token rotation.
- Rate limiting is Redis-backed.
- File uploads validated by MIME sniffing + size limits.
- LLM outputs are always validated against schemas (no raw JSON output to UI).
- Proposal generation writes audit logs.
