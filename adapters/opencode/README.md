# OpenCode Adapter

Native DevFlow integration for OpenCode v2.4+ (verified against v2.4.3 — see
`docs/compatibility-matrix.md`).

## Contents

| Path | Installs to (project) | Purpose |
|---|---|---|
| `agents/{planner,implementer,reviewer,ui-ux-designer}.md` | `.opencode/agents/` | Subagents; tool restrictions enforced via permission rules (M0-T4) |
| `commands/devflow-{start,resume,status,next,pause,done}.md` | `.opencode/commands/` | Opt-in entry points (`/df-*`) |
| `commands/df-sync-feedback.md` | `.opencode/commands/` | On-demand MR/PR feedback sync (Git Provider & MR/PR Feedback Loop, v1.1) |
| `skills/<id>/SKILL.md` | `.opencode/skills/` | Workflow skills, all `opencode/autoinvoke: false` (loaded by ID during a run only) |
| `AGENTS-POINTER.md` | appended to `AGENTS.md` | Opt-in rule for ordinary sessions |

Install steps: `docs/adoption-guide.md`.

## Design notes

- **Entry = commands.** Skills are hidden from the model (`autoinvoke: false`) so ordinary
  sessions advertise nothing (DV-01); the Orchestrator and subagents load them by
  explicit ID during a run.
- **Permissions are the boundary, prose is defense-in-depth.** Planner/Reviewer are
  read-only by rule, not by promise; the Implementer may not run `git *` and asks before
  shell commands; the Designer writes only under `.devflow/runs/**`.
- **Subagent output = persisted file.** Verified caveat: subagents paraphrase mandated
  reply formats; the run contract is the artifact file, never the chat reply.
- Workflow contracts install to `.devflow/workflow/` (versioned with the project) so
  commands and agents can reference them without the framework repo being present.
  Canonical skills additionally install to `.devflow/workflow/skills/` as readable
  references — the discoverable copies for the harness live in `.opencode/skills/`.

## Consistency with canonical

`../CONSISTENCY.md` defines the drift checklist. Regenerate copies from `core/` /
`agents/` / `skills/`; never hand-edit installed copies.
