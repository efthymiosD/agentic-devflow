# Architecture

DevFlow is a **harness-native AI software delivery framework**: the workflow lives in
Markdown contracts, skills, and subagent definitions executed by the installed AI coding
harness (OpenCode today, Claude Code as a scaffolded port). There is **no custom CLI in
the MVP**.

## Layers

```text
┌─────────────────────────────────────────────────────────────┐
│ Harness adapters (thin)                                     │
│   .opencode/ agents + commands + skills  |  .claude/ (TBD)  │
├─────────────────────────────────────────────────────────────┤
│ Canonical agents & skills (harness-agnostic prompt bodies)  │
├─────────────────────────────────────────────────────────────┤
│ Core contracts (source of truth)                            │
│   orchestrator, workflow-policy, states, approval-rules,    │
│   quality-contract, skill-registry, templates               │
├─────────────────────────────────────────────────────────────┤
│ Per-project runtime state (.devflow/ in each project)       │
│   config.yaml · knowledge/ · specs/ · runs/ · local/        │
└─────────────────────────────────────────────────────────────┘
```

## Actors

| Actor | Role | Enforced boundaries |
|---|---|---|
| **Main AI Orchestrator** | Runs the workflow: intake, delegation, state updates, reports | Never edits production code; never bypasses approvals; all side-effecting decisions rely on persisted approvals and verified Git/remote state |
| **Planning subagent** | Produces scope, subtasks, behavior manifest draft, estimate | Read-only (no edit/shell permission in adapters) |
| **Implementation subagent** | One at a time; writes code + focused tests for one subtask | Bounded to applicable capability skills |
| **Review subagent** (optional hybrid mode) | Independent risk-triggered review | Read-only |
| **UI/UX Design subagent** (conditional) | HTML/CSS mockups + design spec during planning | Only when `ui_design: required` |
| **Human owner** | Plan approval, subtask approval, commit, `Next`, `Mark as Done` | Cannot be delegated or automated |

## Inviolable invariants

1. **Planning approval is never bypassable** — in any profile, including `autonomous`.
2. **One active Implementation Agent** — sequential subtasks, no parallel worktrees in MVP.
3. **`Mark as Done` is human-only** — merges, passing CI, and test suites never close a feature.
4. **Sessions are disposable** — `.devflow/runs/<RUN-ID>/state.json` plus artifacts are the
   source of truth; every resume reconciles recorded Git branch/head against reality.
5. **A prompt is not a security boundary** — where the harness offers real permission
   enforcement (OpenCode permission rules), adapters use it; prose is defense-in-depth.
6. **Non-idempotent external operations** (commit/push/PR/merge/publish) record an intent
   ID and expected target revision *before* executing; on resume, verify-then-act, never
   blind retry. Uncertainty ⇒ stop and ask the human.

## Data flow per feature

```text
spec → discovery → grilling → plan (Planner) ─┬─→ UI mockups (Design, if applicable)
                                              └─→ behavior manifest draft
     → Planning Approval Brief → OWNER APPROVAL (hash-pinned)
     → per subtask: Implement → review → verify → brief → OWNER ACCEPT (+ commit/Next)
     → FINAL_VERIFYING → AWAITING_FEATURE_ACCEPTANCE → OWNER 'Mark as Done' → DONE
```

## Future migration path

The future Java CLI consumes `core/` schemas (config, plans, behavior manifests, state
files) directly. Orchestration logic will be **reimplemented** as a deterministic state
machine — Markdown contracts are specs, not transpilable code. Schemas carry
`schema_version` and must gain migration tests before any breaking change.
