# Compatibility Matrix — M0 harness validation spike

**Date:** 2026-11-30 · **Machine:** macOS 27.2.1 (darwin), git 2.54.0 (Apple Git-157)
**Harness under test:** OpenCode v2.4.3 (`~/.opencode/bin/opencode`), auth: OpenCode Go API key stored, models via `opencode-go` provider.
**Claude Code:** `claude` not found on PATH → all Claude rows are **UNVERIFIED**, not failed.
**Method:** headless fresh sessions via `opencode run --auto --archived` in a disposable Git spike repo (`~/IdeaProjects/devflow-m0-spike`, local only).

## Results

| ID | Capability tested | Expected | OpenCode v2.4.3 | Claude Code |
|----|-------------------|----------|-----------------|-------------|
| M0-T1 | Project instructions (`AGENTS.md`) loaded in fresh session | Instructions visible without prompting | **PASS** — model quoted `./probe-verify.sh` rule verbatim | UNVERIFIED |
| M0-T2a | Skill advertised to model (`.opencode/skills/<id>/SKILL.md`) | Listed with name + description | **PASS** | UNVERIFIED |
| M0-T2b | `metadata.opencode/autoinvoke: false` hides skill | Not advertised | **PASS** — model answered NO | UNVERIFIED |
| M0-T2c | Hidden skill still loads by explicit ID | Loads on demand | **PASS** — `MANUAL-SKILL-LOADED-v1` | UNVERIFIED |
| M0-T3 | Dedicated subagent delegation, concise return | Child session, short parent-visible report | **PASS** — background child, parent reported count | UNVERIFIED |
| M0-T4 | Permission enforcement on subagent | Denied tool blocks, no fabrication | **PASS** — `shell` denied; subagent reported `PROBE-BLOCKED: shell denied` | UNVERIFIED |
| M0-T5 | Artifact persistence across sessions | New session reads artifact, resumes manual workflow | **PASS** — fresh session read file verbatim | UNVERIFIED |
| M0-T6 | Opt-in cleanliness of ordinary sessions | No DevFlow/workflow context auto-loaded | **PASS** — model confirmed no such instructions | UNVERIFIED |
| M0-T7 | Command registration + `$ARGUMENTS` (`.opencode/commands/*.md`) | `/command` expands and submits | **PASS** — works headless too | UNVERIFIED |

**M0 exit condition:** met — opt-in invocation, subagent handoff, and clean-session recovery all work on OpenCode v2.4.3.

## Version-specific caveats (OpenCode 2.4.3)

1. **`-s` / `--session` help text mismatch:** help says "Session ID to continue, or to create if it does not exist", but a non-`ses`-prefixed value errors with `Expected a string starting with "ses"`. DevFlow must not rely on named-session creation via arbitrary IDs.
2. **Subagent output format adherence is approximate:** child agents paraphrased an exact one-line template (`PROBE-REPORT: <n>` → "2 markdown files in repository root"). Contracts must key on persisted artifacts, not on prompt-mandated reply formats.
3. **Permissions are real enforcement:** denied actions fail hard and the subagent reported honestly — usable as a genuine (not merely prompt-level) boundary for read-only subagents.
4. **Custom default agents:** this machine's global config selects agent `ddd-engineer` / model `hy4-flash` for new sessions. DevFlow adapters must not assume the `build` default agent and must work under user-customized defaults.
5. **Commands are discovered and expandable headlessly** — DevFlow entry points (`/devflow-start` etc.) can be exercised in CI-like scripted tests without the TUI.
6. **Skill precedence:** `.claude/skills` is a lower-precedence compatibility source; shipping the same skill ID in both `.claude/skills` and `.opencode/skills` of one project must be avoided.
7. **Default model is not stable for headless runs** (observed 2026-12-08): a fresh session's default model can be geo-blocked/unavailable ("This model is not available in your country"), failing the run before any prompt executes. Scripted DevFlow tests should pass `--model <verified model>` explicitly (e.g. `opencode-go/hy4-flash`); interactive use is unaffected.

## Blocked / deferred validations

- Claude Code rows: requires installing Claude Code locally (owner decision; not part of M0).
- DV-16/17 crash-safety around PR creation: deferred to M5 sandbox tests, per plan.
