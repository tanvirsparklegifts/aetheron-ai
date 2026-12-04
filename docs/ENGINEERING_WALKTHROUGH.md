# AETHERON Engineering Walkthrough

## Project status

AETHERON is an early-stage personal AI platform preview. The public repository contains a Next.js web interface and a FastAPI cloud API with a server-side Groq-compatible model adapter. It is not a production-ready multi-tenant autonomous agent platform. Windows and Android companions and several orchestration capabilities remain planned.

## High-level architecture

```text
Next.js web client
   |
   | HTTPS + Supabase access token
   v
FastAPI Cloud API
   |-- Supabase Auth: validate caller token
   |-- Supabase Data API: forward caller JWT so database RLS remains authoritative
   |-- Groq-compatible provider adapter: server-side model request
   |-- Optional research provider integration
   |
Supabase Auth / Postgres (RLS policies)
```

## Implemented API areas

- **Authentication boundary**: protected routes require a Bearer token; the API validates it through Supabase Auth.
- **Data access**: Supabase Data API requests forward the caller's authorization token rather than using a service-role key for user data access, allowing database RLS to remain authoritative.
- **Chat**: validates message roles, conversation length, final user-message ordering, and supported response-language locales before calling the server-side provider adapter.
- **Memory**: authenticated list, create, update, and delete endpoints. Memory access is scoped through the authenticated user's database permissions.
- **Research**: authenticated research-search endpoint with query validation and provider configuration checks.
- **Provider adapter**: reads the Groq API key from server environment variables and does not return it to the client.
- **Web client**: Next.js/React dashboard with a Supabase client integration.

## Run locally

### Cloud API

```bash
cd apps/cloud-api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Configure secrets and service URLs in the local environment.
uvicorn app.main:app --reload
```

Useful endpoints:
- `GET /health`
- `GET /docs`
- `POST /api/v1/chat`
- `GET/POST /api/v1/memories`
- `POST /api/v1/research/search`

### Web client

```bash
cd apps/web
npm install
npm run lint
npm run build
npm run dev
```

## Verification

The main-branch GitHub Actions workflow runs:
- Web: Node.js 22, ESLint, and Next.js production build.
- Cloud API: Python 3.12, dependency installation, and pytest.

Backend tests cover health/root status, authentication requirements, request validation, provider invocation, memory authorization/RLS behavior, knowledge references, research validation, and action-policy decisions. Check the Actions run linked from the repository before relying on CI status for a later commit.

## Security boundaries and known limitations

- Supabase authentication and database authorization depend on correctly configured server environment variables and database RLS policies.
- The in-memory request limiter is best-effort and per process; it is not a global or distributed rate limiter.
- The model provider requires a server-side API key. Never put provider keys in frontend code or commit them.
- A passing CI workflow does not prove the hosted service is deployed, correctly configured, or production secure.
- Persistent memory and authenticated data access are early implementations; review schema, RLS policies, retention, and deletion behavior before handling sensitive data.
- A comprehensive audit trail, shared rate limiting, backups, deeper security review, and production hardening remain outstanding.
- The repository's root README lists device companions and broader autonomous capabilities as planned; do not describe those as completed.

## Suggested discussion topics

1. Why validate the Supabase access token server-side rather than trusting client identity claims.
2. How forwarding the caller JWT preserves database RLS as the data authorization boundary.
3. Why the provider key belongs only in server environment variables.
4. How request validation limits untrusted input and conversation size.
5. Why an in-memory per-process rate limiter does not protect a horizontally scaled deployment.
6. What is required for production readiness: shared rate limiting, audit events, observability, retries/timeouts, threat modeling, privacy controls, backups, and deployment verification.

## Repository entry points

- `apps/cloud-api/app/main.py`
- `apps/cloud-api/app/providers.py`
- `apps/cloud-api/app/policy.py`
- `apps/cloud-api/tests/`
- `apps/web/app/`
- `.github/workflows/ci.yml`
