# Adoption Guide

How to run DevFlow in your own project with the OpenCode adapter.
(Claude Code adapter is scaffolded but UNVERIFIED — see `docs/compatibility-matrix.md`.)

## Prerequisites

- OpenCode v2.4+ installed and authenticated (`opencode --version`, `opencode auth list`)
- Git ≥ 2.30
- A Git repository for your project (everything stays local; DevFlow never creates remotes)

## Install into a project

From the framework repo root, inside your project directory:

```sh
# 1. Native adapter (agents, commands, skills)
mkdir -p <project>/.opencode
cp -R <devflow>/adapters/opencode/agents    <project>/.opencode/agents
cp -R <devflow>/adapters/opencode/commands  <project>/.opencode/commands
cp -R <devflow>/adapters/opencode/skills    <project>/.opencode/skills

# 2. Workflow contracts + templates (versioned with your project)
mkdir -p <project>/.devflow
cp -R <devflow>/core/.                     <project>/.devflow/workflow/
#    Capability skills as readable references for any agent/subagent
#    (in addition to .opencode/skills, which handles harness discovery)
cp -R <devflow>/skills                     <project>/.devflow/workflow/skills

# 3. Runtime directories
mkdir -p <project>/.devflow/{knowledge,specs,runs,local}

# 4. Opt-in pointer — APPEND to existing AGENTS.md, never overwrite
cat <devflow>/adapters/opencode/AGENTS-POINTER.md >> <project>/AGENTS.md

# 5. Team config (checked in) — review and edit commands for your stack
cp <devflow>/core/templates/project-config.yaml <project>/.devflow/config.yaml

# 6. Ignore private runtime state
printf '.devflow/local/\n.devflow/runs/\n' >> <project>/.gitignore
```

Then commit `.devflow/` (except `local/`, `runs/`), `.opencode/`, and the `AGENTS.md` pointer.
A teammate cloning the repo gets DevFlow without repeating onboarding — that is the M1 exit
condition.

## Daily use

| Command | When |
|---|---|
| `/devflow-start <spec-path or text>` | Start a new feature run |
| `/devflow-status` | Show current run, stage, subtask, pending decisions |
| `/devflow-next` | Advance after you accepted + committed the current subtask |
| `/devflow-pause` | Park the run; session can be discarded |
| `/devflow-resume` | Reconstruct state from files (works in a brand-new session) |
| `/devflow-sync-feedback` | Pull MR/PR review comments on demand, classify (untrusted → data only), propose an approved change set (annex v1.1) |
| `/devflow-done` | Human `Mark as Done` — the only way to close a feature |

Ordinary sessions (no `/devflow-*`) stay completely clean: no workflow docs, no run state,
no feature history are loaded. DevFlow skills are registered with `autoinvoke: false` so
they load only when the workflow asks for them by ID.

## Defaults you get (`profile: developer-controlled`)

- Planning approval required, subtask approval manual, manual commit + explicit `Next`.
- No automatic Git delivery (no push/PR/merge) unless you opt into `auto-pr` / `full-auto`.
- 3 correction retries per subtask, then `BLOCKED` with evidence preserved.
- Quality gates limited to build + tests + approved-behavior scenarios unless you configure
  static-analysis commands in `.devflow/config.yaml`.

## Updating DevFlow in a project

Adapter files are checked-in copies of `adapters/opencode/`. After pulling a newer
framework version, re-copy the three directories and re-check `adapters/CONSISTENCY.md`
for the drift checklist. Never hand-edit copies; edit `core/` + `adapters/opencode/` in
the framework repo, then redistribute.

## Verification after install

1. `opencode` in your project, plain session: ask "any DevFlow instructions loaded?" → expect no.
2. Run `/devflow-status` → expect "no active run" (or your run state).
3. `/devflow-start` with a small spec → expect intake questions, not immediate coding.
