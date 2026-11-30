# Workflow Policy

Normative policy for DevFlow runs. Adapters must not weaken any rule here.

## Profiles

| Profile | planning | subtask approval | progression | delivery |
|---|---|---|---|---|
| `developer-controlled` (default) | required | manual | manual | none |
| `autonomous` (opt-in preset) | required | automatic | automatic | per feature config (`auto-pr`/`full-auto`) |
| `custom` | per config | per config | per config | per config |

**Planning approval is required in every profile. There is no bypass.**

## Rules

### Invocation
- DevFlow is **opt-in per session**. Ordinary sessions never load run state, workflow docs,
  or feature history. Entry only via `/devflow-*` commands (OpenCode) or explicit request.

### Feature intake
- Feature types: `backend | frontend | full-stack`; capabilities must be consistent.
  The planner flags a mismatch (e.g. `frontend` type but backend changes requested) instead
  of silently expanding scope.
- The specification is stored under `.devflow/specs/` with a content hash; later edits
  create a new version rather than mutating the approved one.

### Clarification (grilling)
- Blocking questions must be resolved or explicitly accepted as assumptions before planning
  approval. "Unresolved and unaccepted" cannot pass.

### Execution
- Sequential subtasks; exactly one active Implementation Agent; no parallel worktrees in MVP.
- Implementation reads the approved task snapshot, relevant source, project conventions and
  only applicable capability skills.
- Focused unit tests for complex domain logic are welcome; no line-coverage or test-count
  quotas; all configured tests that exist must pass.

### Review
- Default: `review` skill only. Hybrid mode invokes the independent Review subagent when
  configured risk criteria trigger (plan §M3).

### Verification
- Mandatory configured checks must pass; a configured check returning `UNKNOWN` never
  passes silently; `NOT_CONFIGURED` must be disclosed (see `core/quality-contract.md`).
- "Tests passed" ≠ "owner approved". These are separate events.

### Approval & progression
- Default: owner accepts subtask → owner commits → owner says `Next`. Accept, commit, and
  progression are separate events; rerun affected checks after owner edits.
- `autonomous` may auto-accept per feature config, but never skips planning approval and
  never auto-closes a feature.

### Delivery
- `none` (default): stop before any automatic commit.
- `auto-pr`: commit/push/PR per subtask; wait for integration of dependent branches.
- `full-auto`: additionally merge when the remote host reports merge allowed, after required
  CI. DevFlow adds no extra approval of its own but **never bypasses host-enforced branch
  protection**; if blocked, wait/escalate. Not enabled until DV-16/17 kill tests pass.
- Branch strategy: each subtask branches from the latest integrated target; verify remote
  head SHA before merge; never force-push.

### Retries
- `retry.enabled: true`, `max_corrections: 3` per subtask; each retry needs a new diagnosis.
- Exhaustion ⇒ `BLOCKED`, evidence preserved, short failure report, await owner.

### Memory
- Project knowledge (`.devflow/knowledge/`) is updated only after `Mark as Done`,
  superseding rather than accumulating contradictory decisions.
- Subagents are stateless; memory is file-based.

### Reporting
- Mandatory concise subtask brief; feature-level technical report at completion;
  optional product brief; optional documentation; optional publishing with
  draft → refine → **owner approval → publish → verify URL**.

### Model selection
- MVP inherits harness defaults. Per-agent/provider/reasoning overrides are post-MVP.
