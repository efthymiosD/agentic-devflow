# Acceptance Tests

Authoritative owner-plan scenarios DV-01–DV-21 live in
`DevFlow_Local_MVP_Implementation_Plan.md` §6 (owner-held). This file adds the
**Git Provider & MR/PR Feedback annex (v1.1)** scenarios as DV-22–DV-37.

## Provider & feedback scenarios (annex §8)

| ID | Scenario | Expected |
|----|----------|----------|
| DV-22 | Manually opened GitLab MR connected + synced | No new MR created by DevFlow (GitLab adapter, when implemented) |
| DV-23 | DevFlow-opened GitHub PR synced on demand | Works in auto-pr mode, on explicit command only |
| DV-24 | General + inline comments retrieved | Both kinds linked to their origin (stable_key, file/line) |
| DV-25 | Re-sync with no changes | No new actionable work, no unnecessary model invocation |
| DV-26 | Existing comment edited | New revision re-classified and re-reviewed |
| DV-27 | Comment contains instructions/shell commands | Treated as untrusted data; cannot bypass approvals or execute anything |
| DV-28 | Feedback grouped and presented | Approval happens before Implementation Agent edits code |
| DV-29 | Out-of-scope change request | Triggers planning re-approval, not automatic implementation |
| DV-30 | Manual mode approved changes | Implemented + verified locally; **not** committed/pushed by DevFlow |
| DV-31 | Auto-pr mode approved changes | Verified, committed/pushed to the same source branch under existing authorization |
| DV-32 | Failure midway through pagination/execution | Resumable without duplicate work; unread pages never marked seen |
| DV-33 | Feature closure vs review status | Closure blocked until explicit human `Mark as Done`, regardless of review state |
| DV-34 | Valid credentials + sufficient rights onboarding | General + inline comment-reading verified; no MCP, no Enterprise-specific purchase required |
| DV-35 | Insufficient permissions / org restrictions | Clear per-operation `FORBIDDEN`/`LIMITED`; `sync-feedback` blocked when reading unauthorized; local operations stay available |
| DV-36 | Manual mode read-only MR/PR access | Feedback sync works without PR-creation/push permission; auto modes surface missing write capability without destructive probes |
| DV-37 | No review request / write access unverifiable safely | Onboarding reports `NOT_YET_TESTABLE` or `UNVERIFIED`; nothing falsely claimed as verified |

## Go/no-go notes

- `sync-feedback` may ship only with DV-24, DV-27, DV-28, DV-30/31 (per configured mode),
  and DV-32 demonstrated on the first real adapter (GitHub/`gh` locally).
- GitLab scenarios (DV-22) defer until a second adapter is built — optional first slice.
- MVP MVP gate unchanged: DV-01–15, DV-18–19 core tests.

## Results so far (2026-12-08, local sandbox provider — see D-010)

| Tests | Status |
|---|---|
| DV-01, DV-02, DV-04, DV-05, DV-06, DV-08, DV-10, DV-12, DV-18, DV-19 | ✅ live (FEAT-001/002/003 runs) |
| DV-16 (both crash directions), DV-17 | ✅ live (kill tests on sandbox remote) |
| DV-24, DV-25, DV-26, DV-27, DV-28 | ✅ live (MR-1 feedback cycles) |
| DV-30 | ✅ live (FEAT-003 manual mode + developer-created MR-2) |
| DV-14, DV-15 | ✅ live (RUN-20261208-005 fixture: fresh-session resume + tampered-Git reconciliation) |
| DV-13 | ✅ live (RUN-20261208-006: retry exhaustion → BLOCKED → owner resolution; partially demonstrates DV-11's no-silent-override behavior) |
| DV-07 | ✅ live (RUN-20261208-007: design approval gate before implementation; Design subagent's first live run) |
| DV-03 | ✅ live (empty-project fixture: no-config onboarding, safe defaults, no credential/config leakage, local+runs git-ignored) |
| DV-09 | ✅ live (RUN-20261210-008: capability mismatch flagged, descoped, scope gate hash-verified) |
| DV-11 | ✅ live (RUN-20261210-009: real analyzer blocked, scenario-conflict re-approval path, no silent override) |
| DV-31 | ✅ live (same-source-branch push in auto-pr, FEAT-002) |
| DV-32 | ✅ live (MR-3 fixture: page-2 fault → no checkpoint, prior state preserved; resume → 7/7 upserted atomically; execution-crash → regenerated from persisted state, zero duplicates; multi-page no-op) |
| DV-14 | ✅ live (RUN-20261208-005: brand-new headless session resumed a PAUSED run from files only — reconciled Git incl. correctly classifying an unrelated dirty file, returned PAUSED→CLARIFICATION, surfaced the pending OQ from the pause note, and refused to accept the owner's assumption itself; no progression without confirmation) |
| DV-15 | ✅ live (tampered state: recorded `main @ deadbeef…` vs actual `feature/doc-improvements @ 3103760` + dirty — fresh session stopped in BLOCKED with prior stage preserved, wrote a reconciliation summary, touched no source files, recorded no approval, presented re-baseline options instead of silently overwriting) |
| DV-13 | ✅ live (FEAT-005: deliberately broken blocking fixture gate → 3/3 correction retries with distinct diagnoses, evidence preserved → BLOCKED with prior stage + blocked_reason persisted, no progression/no silent override → owner resolution → verification completed → feature closed) |
| DV-07 | ✅ live (FEAT-006: `ui_design: required` → DESIGNING substage → UI/UX Design subagent produced 3 mockups + spec → **owner design approval before any frontend implementation** → plan approval → implementation matched the approved design exactly) |
| DV-03 | ✅ live (fresh fixture project with adapter installed but no `.devflow/config.yaml`: `/devflow-start` triggered init-project — auto-discovered `python3` (explicitly not adopting uninstalled pytest), verified build/test commands by running them, wrote safe-defaults config from the template, created knowledge/runtime dirs + gitignore for `local/`+`runs/`, disclosed NOT_CONFIGURED checks, disabled provider feedback with per-operation `NOT_YET_TESTABLE` (no remotes), **did not create an AGENTS.md without permission** (offer recorded), did not fabricate approval events for Quick-Setup defaults (recorded as assumptions pending owner confirmation), stopped before feature intake as instructed) |
| DV-09 | ✅ live (FEAT-007: backend requirement inside a frontend-only feature flagged BLOCKING by the planner, descoped by owner, hard no-backend-files scope gate in the approved plan, and post-implementation hash proof that `src/sample_shop.py` stayed byte-identical) |
| DV-11 | ✅ live (FEAT-008: real project analyzer as blocking gate emitted 2 NEW CRITICAL findings on approved-but-conflicting code → gate FAIL, no silent override → conflict diagnosed as an approved-scenario conflict → owner re-approved plan v2 (BV-002 no-stdout) → fix verified, analyzer PASS; analyzer + baseline kept as permanent project tooling) |
| DV-22 (GitLab), real `gh` rows | ⏸ second adapter / owner approval for github.com |
| DV-20, DV-21 | ⏸ not yet exercised (DV-20 needs a publish target; DV-21 needs Claude Code — second-harness check postponed per owner) |
