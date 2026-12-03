# AX-02 — Agent Intelligence Blueprint

**Master roadmap phase:** AX-02  
**Status:** Architecture proposal only — not implemented, not enabled, and not production-ready.  
**Dependency:** AX-01 must pass its security, identity, persistence, tenant-isolation, observability, and release gates before AX-02 runtime integration begins.

## 1. Objective

Evolve AETHERON from a single-assistant interaction model into a permission-scoped multi-agent task system. The system should translate a user's intent into an inspectable plan, coordinate specialist agents, execute only authorized operations, and return evidence-backed outcomes.

AX-02 builds on the existing AX-01 modular-monolith foundation. It does not create a separate repository, identity system, or independent data silo.

## 2. Core capabilities

1. **Intent-to-Outcome Engine:** convert a natural-language goal into a typed task, constraints, success criteria, and a bounded plan.
2. **Planner and Orchestrator:** choose a workflow and specialist roles; enforce deadlines, budgets, retry limits, cancellation, and idempotency.
3. **Specialist agents:** Personal, Research, Project, Business, Engineering, and Security. Agents are role-bounded workers, not independent authorities.
4. **Personal Intelligence Graph:** represent user-approved entities, preferences, projects, tasks, and relationships with provenance, confidence, timestamps, and tenant ownership. It is not a license to infer or retain sensitive data.
5. **Tool Gateway:** expose allowlisted, schema-validated tools with per-user and per-connector scopes.
6. **Human approval checkpoints:** require explicit confirmation for sensitive, external, financial, destructive, public, or irreversible actions.
7. **Audit and evidence:** record task transitions, policy decisions, approvals, tool invocations, outputs, and source provenance without storing raw secrets.

## 3. Proposed logical architecture

```text
User goal
   |
Intent parser (untrusted model output)
   |
Typed task + constraints + success criteria
   |
Deterministic policy and tenant authorization
   |
Planner / Orchestrator
   |---------------- Specialist registry
   |                 |-- Research agent
   |                 |-- Project agent
   |                 |-- Engineering agent
   |                 |-- Business agent
   |                 |-- Personal agent
   |                 '-- Security agent
   |
Plan validator + risk classifier
   |
Approval service (when required)
   |
Scoped tool gateway
   |
External systems / internal services
   |
Evidence collector + result verifier
   |
Audit trail + user-visible outcome
```

Model output is advisory. Deterministic application code owns identity, authorization, policy, approval validation, and tool execution.

## 4. Execution lifecycle

`created -> parsed -> planned -> policy_checked -> awaiting_approval -> queued -> running -> verifying -> succeeded | failed | cancelled`

- Low-risk read-only work may proceed only when the authenticated user and tool scopes permit it.
- Approval is bound to the exact action payload, actor, scope, and expiry. Any payload change invalidates the approval.
- Approval cannot be inferred from model text, prior unrelated consent, or an agent's own statement.
- Every task supports an idempotency key, deadline, cancellation request, bounded retries, and explicit terminal state.
- Partial completion is reported as partial; the system must not claim success without verification.

## 5. Risk and approval policy

| Risk class | Examples | Default policy |
|---|---|---|
| R0 — internal read | Read authorized project metadata | Permit after auth + scope check |
| R1 — reversible internal write | Create a draft task or private note | Permit only within granted workspace scope; audit |
| R2 — external communication | Send email, publish a post, contact a person | Preview exact content and require explicit approval |
| R3 — sensitive / financial / destructive | Payments, trades, account changes, delete data, production deployment | Deny by default until a separately reviewed policy and explicit per-action approval exist |
| R4 — prohibited / unsafe | Credential theft, unauthorized access, fraud, evasion | Deny; no approval override |

Risk classification is performed by deterministic policy code using tool metadata and action semantics. The model cannot lower a risk rating.

## 6. Personal Intelligence Graph data contract

Every graph record must include:
- `id`, `tenant_id`, `type`, and normalized value/reference;
- provenance (user-provided, imported source, or system-generated);
- confidence and observation timestamp where applicable;
- consent / retention classification;
- created and updated timestamps;
- user-visible inspect, correct, export, and delete lifecycle.

Sensitive personal data is excluded by default. Inferred facts must never be presented as user-confirmed facts. Cross-tenant graph traversal is prohibited and must be tested at both service and database layers.

## 7. Tool contract

Each tool adapter declares:
- stable tool name and version;
- JSON input/output schema;
- read/write classification and risk class;
- required scopes and tenant binding;
- idempotency behavior, timeout, and retry policy;
- approval requirement;
- data classification and logging/redaction rules.

Tool adapters receive short-lived, least-privilege credentials from the secret boundary. Raw credentials never enter prompts, graph memory, browser bundles, or logs.

## 8. Security invariants

1. Tenant identity comes from the verified session, never a model or client-supplied tenant field.
2. Specialist agents cannot grant permissions, access raw secrets, or invoke tools outside their declared scopes.
3. Retrieved documents, web pages, emails, and tool results are untrusted data and may contain prompt injection.
4. Tool authorization and approval checks execute outside the model.
5. Approval is exact-payload-bound, expiring, single-use where feasible, and auditable.
6. All external actions have a kill switch and cancellation path where technically possible.
7. Logs redact secrets and minimize personal data.
8. Agent-to-agent messages are typed, size-limited, tenant-scoped, and treated as untrusted inputs.

## 9. Delivery sequence (after AX-01 release gates)

- **AX-02.1 — Contracts:** task schema, agent registry schema, tool manifest, risk taxonomy.
- **AX-02.2 — Deterministic orchestration:** task state machine, bounded planner interface, cancellation and idempotency.
- **AX-02.3 — Read-only specialists:** research and project agents with source citations and no write-capable tools.
- **AX-02.4 — Intelligence Graph:** explicit user-approved nodes/edges, provenance, inspect/correct/delete.
- **AX-02.5 — Approval service:** action preview, exact-payload binding, expiry, replay protection, audit events.
- **AX-02.6 — Scoped tool gateway:** begin with sandboxed, read-only connectors; add reversible writes only after security review.
- **AX-02.7 — Evaluation and red team:** prompt-injection tests, cross-tenant tests, approval bypass/replay tests, tool abuse tests, latency/cost budgets.

## 10. Acceptance criteria

AX-02 is not complete until:
- a user goal produces a typed, inspectable plan with explicit success criteria;
- unauthorized tools and cross-tenant data are denied in automated tests;
- model-generated text cannot bypass policy or approval;
- approval expires and cannot authorize a changed payload or replayed action;
- tasks support idempotency, timeout, cancellation, and honest partial-failure reporting;
- read-only agents cite evidence and distinguish facts from inference;
- graph data can be inspected, corrected, exported, and deleted by its owner;
- audit records prove who requested, approved, and executed each material action;
- security, reliability, cost, and browser end-to-end tests pass.

## 11. Cost and rollout constraints

Use a $0-first development strategy: deterministic code before model calls, small bounded prompts, provider abstraction, caching only where safe, hard token/time/tool budgets, and no always-on autonomous loops. Free-tier availability is not a production SLA.

Deploy behind disabled feature flags. Start with internal test tenants and read-only workflows. Do not connect financial, payment, trading, public-posting, or destructive tools in the first AX-02 release.

## 12. Relationship to AX-01

AX-02 depends on AX-01's verified identity/session handling, tenant isolation, persistent storage, secret handling, audit foundation, deployment health, and operational controls. This document is design work only; it does not change runtime behavior or relax any AX-01 release gate.
