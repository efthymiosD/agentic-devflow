# Agentic DevFlow

**Agentic DevFlow** ("DevFlow") is a reusable, harness-native AI software delivery
framework: an AI orchestrator delegates to planning, implementation, review, and design
subagents under explicit human approval gates. Sessions are disposable; approved
requirements, project knowledge, verification evidence and workflow state are persistent.
Humans own final acceptance; skills and agents do not silently override it.

- **Verified on OpenCode v2.4.3** (all core flows tested live). Claude Code adapter is
  scaffolded but unverified — see `docs/compatibility-matrix.md`.

---

## How it works

You start a feature with one command. From there, the framework runs a fixed,
auditable pipeline — the AI does the work, but every gate that matters is yours:

```text
  you: /df-start <spec>
     │
     ▼
  INTAKE ──► DISCOVERY ──► GRILLING ──► PLANNING ────────► ✋ PLAN APPROVAL (hash-pinned)
              (codebase     (blocking     (Planner            │ you approve the exact plan +
               inspection)   questions,    subagent: scope,    │ behavior manifest, or answer
                             assumptions)  tasks, scenarios)   │
                                                               ▼
     ┌───────────────────────── sequential, one subtask at a time ◄─────────────┐
     │                                                                          │
     │   IMPLEMENT (Implementer subagent) → REVIEW → VERIFY (real gates)        │
     │        → ✋ SUBTASK APPROVAL → commit → ✋ Next ───────────────────────────┘
     ▼
  FINAL VERIFYING ──► ✋ AWAITING FEATURE ACCEPTANCE ──► you: /df-done
```

**The moving parts:**

- **Orchestrator** (your main agent session) — drives the pipeline, delegates, and never
  touches production code itself.
- **Subagents** — `planner` (read-only), `implementer` (bounded, git-denied),
  `reviewer` (read-only), `ui-ux-designer` (writes only mockups). Tool restrictions are
  enforced by real harness permission rules, not promises.
- **Skills** — 13 on-demand workflow skills (discovery, backend/frontend, testing,
  review, quality-verification, delivery, feedback-sync, …) loaded only when the
  pipeline asks for them.
- **Behavior Verification Manifest** — every feature ships with owner-approved, frozen
  scenarios (public-API boundary, concrete inputs, observable outputs). A passing test
  that doesn't meaningfully assert the scenario counts as a defect.
- **Quality gates** — your project's real commands (build, tests) plus any analyzer you
  wire up; results are `PASS / FAIL / UNKNOWN / NOT_CONFIGURED` — configured checks that
  fail block the run, and unconfigured ones are disclosed, never silently skipped.
- **Durable state** — `.devflow/runs/<RUN-ID>/state.json` + artifacts are the source of
  truth. Close the terminal, crash, come back next week: `/df-resume` reconstructs
  everything from files and reconciles it against actual Git/remote state before
  proceeding. A wrong branch or unrecorded push is stopped and shown to you, never
  silently "fixed".

**Safety model, in one line:** every non-idempotent action (commit, push, PR, merge,
publish) is recorded as an intent *before* it runs and verified against reality after —
and anything the contract calls "owner-only" (plan approval, feature closure, weakening
an approved scenario) can only come from you.

---

## Getting started

### 1. Install into your project (one command)

From a checkout of this repo:

```sh
git clone https://github.com/efthymiosD/agentic-devflow.git
agentic-devflow/install.sh /path/to/your/project
```

`install.sh` copies the verified OpenCode adapter (agents, commands, skills), the workflow
contracts, creates the runtime directories, appends the opt-in pointer to `AGENTS.md`
(never overwrites), and updates `.gitignore`. Flags: `--lean` skips the
`.devflow/workflow/skills` reference copies (rely on the skill-tool copies in
`.opencode/skills` — no duplication). Config onboarding is *not* done by the script —
the first `/df-start` runs it from repository evidence, asking only what it cannot discover.
(Distribution as a proper package — npm/Homebrew — is on the roadmap; the script is the
MVP-grade one-command install.)

Commit `.devflow/` (except `local/`, `runs/`), `.opencode/`, and the `AGENTS.md` pointer —
teammates get DevFlow by cloning, no repeated onboarding.

### 2. First run

```
/df-start <spec file or paste your feature description>
```

The first invocation runs lightweight **onboarding**: it inspects your repo, auto-discovers
language/build/test commands (verifying them by actually running them), writes a
team-shared `.devflow/config.yaml`, and asks only what it couldn't discover. Ordinary
sessions stay completely clean — DevFlow loads nothing unless you invoke it.

### 3. Daily commands

| Command | What it does |
|---|---|
| `/df-start <spec>` | Start a feature (intake → discovery → grilling → plan → **your approval**) |
| `/df-status` | Read-only: run, stage, subtask, pending decisions |
| `/df-next` | Advance after you accepted + committed a subtask |
| `/df-sync-feedback` | Pull MR/PR review comments on demand, classify, propose an approved change set |
| `/df-pause` / `/df-resume` | Discard the session and reconstruct from files in any new session |
| `/df-done` | Human `Mark as Done` — the *only* way to close a feature |

---

## Why not just use the harness directly?

A plain harness session is a brilliant pair programmer with amnesia and no receipts.
DevFlow keeps the intelligence and adds the delivery discipline:

| Concern | Plain harness | Agentic DevFlow |
|---|---|---|
| **Requirements** | "Just implement it" — assumptions stay implicit in chat | Blocking questions surfaced and answered *before* code; every assumption explicitly accepted by you |
| **Plan quality** | Ad-hoc, generated mid-conversation | Read-only planner subagent; hash-pinned plan you approve before any code exists |
| **Behavior contract** | "It works" = tests pass | Frozen scenario manifest; 100% of approved scenarios linked to passing tests that *meaningfully* assert them |
| **Session death** | Context lost; you re-explain everything | Files are the truth: resume in any new session, crash-safe, reconciled against Git reality |
| **Quality gates** | Whatever the model remembers to run | Your configured commands run every subtask; analyzer findings block; `NOT_CONFIGURED` is disclosed, never faked |
| **Scope control** | Silent drift is common | Capability mismatches flagged (frontend-only stays frontend-only); scenario weakening needs *your* re-approval |
| **Review feedback** | Paste comments manually, hope | On-demand sync: comments normalized, classified (untrusted input never executed), proposed changes require your approval |
| **Autonomous drift** | The agent decides, you discover | Approvals are structural: commit/accept/close are separate events only you can trigger |
| **Multi-agent chaos** | One mega-prompt does everything | Bounded subagents with enforced permissions; one implementer at a time |
| **Time accounting** | Nobody knows how long it really took | Feature Delivery Time from persisted timestamps — start to your `Mark as Done`, pauses included, formatted for humans |
| **Token burn** | Every session re-reads the world; big transcripts, repeated context | Structured, token-frugal pipeline (below) |

### Token & attention economy

The pipeline is structured specifically so the model pays for relevance, not volume:

- **On-demand skills.** Harness skills are listed by one-line description; the *body*
  loads only when the stage needs it. Plain sessions load nothing at all.
- **Subagent context isolation.** Each subagent starts with a fresh context carrying
  exactly its inputs (subtask snapshot, manifest, conventions) and returns a short
  report — the orchestrator never absorbs an implementer's full working transcript.
- **Files over chat.** Plans, manifests, reports, and evidence live in `.devflow/`;
  resuming reads the state file and referenced artifacts, not a bloated conversation.
- **Path-referenced context.** The orchestrator's working set is the current stage's
  instructions + the active subtask snapshot + the applicable skills; everything else
  is a file path, not inline content. Other features' histories are never loaded.
- **Scan-sized reports.** Subtask briefs target a 30–60-second read; raw logs and full
  analyzer output stay in artifacts, referenced by path.
- **Read-only reviewers answer with findings**, not restatements of your diff.
- **Pause/resume without replay.** `/df-pause` + `/df-resume` move a run between
  sessions with no re-priming overhead — the state file *is* the context.

The honest cost: DevFlow adds ceremony. For a one-line fix, plain harness usage wins.
For a feature that someone else will have to maintain — or that you'll return to after
two weeks — the receipts, gates, and durable state are the difference between
"the AI said it's done" and **"here's the approved evidence that it's done."**

---

## Documentation

- `docs/adoption-guide.md` — install and onboard (detailed)
- `docs/architecture.md` — layers, actors, invariants
- `docs/workflow-contract.md` — stage machine, artifact contracts, safety protocols
- `core/quality-contract.md` — gate semantics (`PASS/FAIL/UNKNOWN/NOT_CONFIGURED`) and the eight measures
- `docs/compatibility-matrix.md` — verified harness capabilities (OpenCode v2.4.3)
- `docs/acceptance-tests.md` — the framework's own test results (30+ scenarios live)
- `docs/decision-log.md` — every design decision, including deliberate omissions
- `examples/sample-project/` — a runnable Python project that went through the full flow

## Status & scope

- **Verified:** OpenCode v2.4.3 (macOS) — onboarding, planning, sequential implementation,
  quality gates, manual/auto-PR delivery, MR feedback loop, crash recovery, publishing.
- **Scaffolded, unverified:** Claude Code adapter (contributions welcome).
- **Deliberately out of the MVP:** parallel worktrees, model/provider overrides, a custom
  CLI, full-auto delivery beyond host-enforced checks (kill-tested only in sandbox so far).

Licensed under the Apache License, Version 2.0 (see `LICENSE`).
