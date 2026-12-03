# AETHERON — Free Development Workflow

This workflow avoids a paid GitHub Copilot subscription. It is the current manual development path; it does not claim that autonomous Copilot agents or external MCP servers are enabled.

## Available now
- The repository contains four role specifications in `.github/agents/`: Solution Architect, Backend Implementer, Security Reviewer, and QA Verification.
- The connected ChatGPT GitHub integration can be used to inspect and make explicitly requested repository changes.
- GitHub Actions runs the existing CI workflow on pushes and pull requests to `main`.
- CI validates the web app with ESLint and a production build, and validates the Cloud API with pytest.

## Working loop
1. Select one bounded task and identify the affected app or module.
2. Ask the relevant specialist role to review the task, constraints, and acceptance criteria. Treat the role files as review checklists when Copilot is unavailable.
3. Inspect the current source and tests before editing. Keep changes within the selected project boundary.
4. Make a focused change and add or update tests where appropriate.
5. Open a pull request when practical; otherwise push a small, reviewable commit.
6. Wait for the AETHERON CI workflow to complete. Resolve failures before calling the change verified.
7. For security-sensitive changes, perform a separate read-only Security Reviewer pass before merge.

## Free local model option
A local model runtime such as Ollama can be paired with a compatible coding assistant in a local IDE. This avoids per-request hosted model charges, but requires a capable computer and local setup; model quality and speed depend on available hardware. Do not send repository secrets or private user data to third-party model endpoints.

## Boundaries
- GitHub Actions CI is automated validation, not an autonomous coding agent.
- The four `.agent.md` files are specifications; their presence alone does not activate Copilot agents.
- No paid Copilot plan, billing address, or payment method is required for the manual workflow described here.
- No external MCP server has been configured at repository level.
- Never commit API keys, access tokens, private keys, recovery phrases, or production customer data.
- Keep AETHERON changes separate from BLACK LOTUS, Aetherium Vault, AERO-X, and EliteAxis Engine.

## Current CI checks
See [AETHERON CI](../.github/workflows/ci.yml). A successful run verifies only the checks executed by that workflow; it does not establish production readiness or security certification.
