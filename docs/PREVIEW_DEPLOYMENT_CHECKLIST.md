# AETHERON Preview Deployment Checklist

**Scope:** Configure the existing GitHub Pages frontend and Render Cloud API preview.
**Status:** Instructions only. No service has been deployed or reconfigured by this document.

## 1. Render Cloud API

Create or update the Render Blueprint using `render.yaml` in this repository. Configure these service environment values in Render:

| Variable | Required | Handling |
|---|---:|---|
| `GROQ_API_KEY` | Yes for Groq chat | Secret; enter in Render dashboard |
| `SUPABASE_URL` | Yes for authentication and database access | Project URL; server-side environment variable |
| `SUPABASE_ANON_KEY` | Yes for authentication and RLS-backed Data API calls | Public/anon project key; server-side environment variable |
| `AETHERON_LLM_BASE_URL` | No, default supplied | Keep the configured Groq-compatible endpoint unless intentionally changing provider |
| `AETHERON_MODEL` | No, default supplied | Keep the configured model unless intentionally changing provider |
| `AETHERON_ALLOWED_ORIGINS` | Recommended | Exact comma-separated browser origins; do not use wildcard origins |
| `AETHERON_CHAT_RPM_PER_IP` | No, default supplied | Preview-only per-process guard; not a production rate limiter |
| `TAVILY_API_KEY` | Optional, Research feature only | Add as a secret manually if Research is enabled |

The Supabase URL and anon key must refer to the same Supabase project used by the frontend. Never use a Supabase service-role key in the browser or as a substitute for caller JWTs. Do not put any secret in Git, build arguments, screenshots, logs, or public repository variables.

After deployment, verify the Render health endpoint returns the expected healthy response. A healthy process does **not** prove that authentication, RLS, chat-provider access, or tenant isolation works.

## 2. GitHub Pages frontend variables

The Pages workflow reads these GitHub Actions **repository variables**:

| Variable | Value |
|---|---|
| `NEXT_PUBLIC_AETHERON_API_URL` | The deployed Cloud API origin, without a trailing slash |
| `NEXT_PUBLIC_SUPABASE_URL` | The same Supabase project URL configured for Render |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | The Supabase anon/publishable key for that project |

These are public frontend build-time values. The anon key is designed to be exposed to clients; database security must come from correctly configured RLS and policies. Never put `GROQ_API_KEY`, `TAVILY_API_KEY`, a service-role key, or any other privileged secret in a `NEXT_PUBLIC_*` variable.

After setting or changing the variables, run the Pages workflow and inspect its build and deploy jobs. The frontend embeds these values at build time, so changing repository variables alone does not update an already-published bundle.

## 3. Preview smoke checks

Run these checks only against the intended non-production preview:

1. Open the published Pages URL and confirm the frontend loads.
2. Confirm browser requests target the intended Render API origin and Supabase project.
3. Confirm signed-out requests to protected API routes are rejected.
4. Sign in with a dedicated test account and verify the authenticated health/chat path expected by the product.
5. Confirm a second test account cannot access the first account's private records or files.
6. Inspect browser bundles and network requests for accidental privileged credentials. The Groq and Tavily keys must remain server-side.
7. Verify CORS accepts the exact deployed frontend origin and rejects an unrelated origin.
8. Record commit SHA, environment, timestamp, browser, and redacted outcomes.

Do not use real personal, financial, identity, or confidential business data during preview testing.

## 4. Release limitations

- The current per-process in-memory rate limiter is best-effort and is not a distributed production control.
- A successful deployment or health check is not a security certification.
- PR #4's private file import remains gated on two-user isolation, signed URL expiry, authenticated upload/download/delete, and cleanup evidence.
- PR #5's conversation state fix remains gated on authenticated browser verification.
- Do not enable public production file intake or describe AETHERON as production-ready until its release gates, monitoring, backups, rate limiting, audit requirements, and independent security review are addressed.
