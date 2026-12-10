# Workflow Contract

Defines the stage machine, artifact contracts, and protocol guarantees DevFlow runs
implement. Normative for all adapters.

## 1. Stages

Full graph and transition rules: see `core/states.md`.

`NEW → DISCOVERY → CLARIFICATION → PLANNING → WAITING_PLAN_APPROVAL → APPROVED →
IMPLEMENTING → REVIEWING → VERIFYING → WAITING_SUBTASK_APPROVAL → WAITING_COMMIT →
WAITING_NEXT → (next subtask) → FINAL_VERIFYING → AWAITING_FEATURE_ACCEPTANCE → DONE`

Auxiliary states: `BLOCKED`, `PAUSED`, `FAILED`.
UI/UX design is a conditional **planning substage** with its own owner approval.

## 2. Stage guarantees

| Stage | Entry condition | Exit condition |
|---|---|---|
| DISCOVERY | Feature run created, spec stored with hash | Codebase/convention findings recorded |
| CLARIFICATION | Ambiguities identified | All blocking questions resolved or explicitly accepted as assumptions |
| PLANNING | Clarification done | Plan draft + behavior manifest draft + (if applicable) approved design exist |
| WAITING_PLAN_APPROVAL | Brief prepared | **Owner approves exact artifact version/hash** |
| APPROVED | Approval recorded | First subtask starts |
| IMPLEMENTING … WAITING_NEXT | Task snapshot in scope | Subtask brief produced, evidence linked, owner acted |
| FINAL_VERIFYING | Last subtask accepted | Integrated build + all mandatory checks pass |
| AWAITING_FEATURE_ACCEPTANCE | Final verification passed | **Human `Mark as Done`** |

## 3. Planning handoff contract

The Planning subagent receives and must return (`core/templates/feature-plan.md`):

1. Source spec reference + content hash, requirements list with stable IDs (REQ-xx).
2. Discovery findings and repository/module boundaries.
3. Open questions — each resolved, or an explicitly accepted assumption.
4. Architecture decision(s) and rejected alternatives.
5. Sequential subtasks: stable IDs (ST-01…), dependencies, affected modules, acceptance criteria.
6. Behavior Verification Manifest draft (`core/templates/behavior-manifest.yaml`): scenario
   ID, description, public API boundary, inputs, observable outputs, criticality, linked tests.
7. Test strategy + quality strategy + project-aware estimate with assumptions (no false precision).
8. If `ui_design: required`: mockup paths + recorded design approval event.

**Owner approval is recorded against exact artifact versions/hashes.** Implementation may
*propose* manifest changes but must never silently delete or weaken an approved scenario;
weakening requires returning to `WAITING_PLAN_APPROVAL`.

## 4. Subtask report contract

Target: scannable in 30–60 seconds. Required fields (template:
`core/templates/task-report.md`): task ID + status; what changed; key technical decisions;
changed files; approved scenarios `passed/total`; configured build/test results; new
blocking findings; warnings; Git revision + dirty state; requested owner action. Raw logs
and full analysis output go to `runs/<RUN-ID>/artifacts/`, referenced by path.

## 5. Operation safety protocol

Before any commit/push/PR/merge/publish:

1. Persist `pending_operation = { intent_id, op, target, expected_head, config_snapshot }`.
2. Execute.
3. Persist the result; clear `pending_operation`.

On resume with a non-null `pending_operation`: inspect actual Git/remote state first.
If the operation provably did not happen, it may be retried. If it provably happened,
record the result and continue. If uncertain: **block and ask the human.** This is a
protocol, not an atomic transaction — agents must run kill-tests (plan DV-16/17) before
full-auto delivery may be enabled.

## 6. Recovery protocol

- **Manual resume (default):** reconstruct state from `runs/<RUN-ID>/`, show a summary to
  the owner, require confirmation before progressing.
- **Automatic resume:** only when reconciliation is unambiguous (clean tree, head matches,
  no pending operation, no exhausted retries). Otherwise downgrade to manual.
- **Retry policy:** `retryEnabled: true`, `max_corrections: 3` per subtask; each retry
  requires a new diagnosis. On exhaustion: preserve evidence, set `BLOCKED`, short failure
  report (`core/templates/failure-report.md`), await owner.

## 7. Feature closure & delivery time

`Feature Delivery Time` = declared workflow start → human `Mark as Done`, inclusive of
pauses and approval waits; stored as timestamps with timezone, formatted minutes/hours/days.
No business-day math, no cross-feature comparison in MVP.

## 8. Skill extensibility

`core/skill-registry.yaml` is a static registry (not a plugin engine). Skills may add
instructions and verification requirements; they may **not** override planning approvals,
state rules, or human `Mark as Done`. A future capability (e.g. mobile) adds capability
entries + build/test commands — never a redesigned workflow.

## 9. MR/PR feedback loop (Git Provider & MR/PR Feedback Loop, v1.1)

Runs on explicit `/df-sync-feedback` only. Full contract: `core/git-provider-contract.md`.

```text
existing MR/PR (developer-created or DevFlow-created per delivery mode)
  → sync-feedback: fetch ALL comments + review state (paginated, on-demand)
  → normalize + upsert checkpoint (runs/<RUN-ID>/feedback/review-state.json)
  → discovery classification → scope/risk assessment
  → proposed-changes.md with citations → EXPLICIT owner approval
  → Implementation Agent: approved changes only
  → tests + review + quality gates
  → mode-specific delivery (manual commits | authorized auto push, same source branch)
  → optional provider reply (only if configured and capability READY)
  → await next developer-triggered sync
```

State/persistence: upserts keyed by provider-scoped `stable_key` with body content hash
and content revision; atomic checkpoint after a fully completed page traversal; on
partial provider failure preserve prior state, report incomplete sync, never mark unread
pages as seen; on resume repeat safely with no duplicate implementation or replies; a
comment edited during implementation is a new input requiring review.

Approval integration: feedback approvals live in the same append-only approvals record
(`approvals.feedback[sync_cycle]`); scope extension reopens planning approval, material
UI change reopens design approval. Closure remains human-only regardless of review status.
