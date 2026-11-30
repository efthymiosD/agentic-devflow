---
metadata:
  opencode/autoinvoke: false
id: init-project
version: 1.0.0
name: Init Project
description: One-time lightweight DevFlow onboarding for a project; auto-discovers tooling and asks only necessary questions.
---

# Init Project

Use when `/devflow-start` (or any DevFlow command) finds no `.devflow/config.yaml`.

## Workflow

1. Inspect the repository yourself first: README, manifests (`package.json`, `pom.xml`,
   `build.gradle*`, `pyproject.toml`, `Cargo.toml`, `go.mod`, …), CI files, existing
   `AGENTS.md`/`CLAUDE.md`, directory layout, and `.devflow/` contents.
2. Derive where practical: language(s), build command, test command, architecture rule
   files (e.g. ArchUnit tests, module boundaries). Never invent commands — only adopt
   what the repo evidence supports.
3. Ask the owner **only** what discovery could not answer, via `Quick Setup` (defaults) or
   `Custom`. Offer `Autonomous` as an explicit preset. Do not ask about models/providers —
   inherit harness defaults (post-MVP feature).
4. Write `.devflow/config.yaml` from `templates/project-config.yaml` with the discovered
   values; disclose any quality check left `NOT_CONFIGURED` due to missing tooling.
5. Create `knowledge/` (memory.md, architecture.md, decisions.md), `specs/`, `runs/`,
   `local/` as needed; ensure `.gitignore` covers `local/` and `runs/`.
6. If an `AGENTS.md` pointer section is missing, offer to append the standard DevFlow
   pointer. **Never overwrite existing AGENTS.md/CLAUDE.md content.**
7. Report what was auto-discovered vs asked, and stop — no feature work in this skill.
