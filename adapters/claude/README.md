# Claude Code Adapter — SCAFFOLD, UNVERIFIED

> **Status per decision D-001:** Claude Code is not installed on the development machine
> (`claude` not found as of 2026-11-30). Every file here is a scaffold derived from
> Claude Code's documented conventions. **Nothing in this directory has been executed or
> verified.** Do not advertise Claude support until M0 is re-run against an installed
> Claude Code and `docs/compatibility-matrix.md` gains PASS rows.

## Contents

- `agents/{planner,implementer,reviewer,ui-ux-designer}.md` — subagent definitions in
  Claude Code frontmatter style (`name`, `description`, `tools`).
- `skills/devflow-start/SKILL.md` … — entry + workflow skills with
  `disable-model-invocation: true` where manual-only invocation is required.
- `CLAUDE-POINTER.md` — the opt-in prose to append to a project's `CLAUDE.md`
  (plan §4.1). Preserve existing rules; insert only the pointer.

## Known open questions to resolve when Claude Code is installed

1. Exact skill frontmatter/metadata keys supported by the installed version (manual-only
   invocation metadata varies by version).
2. Subagent tool-permission model strength (can `tools:` fully deny `Bash`/`Edit`?).
3. Whether project `.claude/skills` collide with OpenCode's `.claude/skills`
   compatibility discovery when both harnesses are used in one repo — avoid duplicate
   skill IDs either way.
4. `CLAUDE.md` instruction loading behavior for nested files and the fallback interplay
   with `AGENTS.md`.

## Verification gate

Re-run the M0 spike (fixture copies exist in `~/IdeaProjects/devflow-m0-spike`) adapted
to Claude Code, fill the Claude column of the compatibility matrix, and only then flip
this status. DV-21 (cross-harness equivalence) remains blocked until then.
