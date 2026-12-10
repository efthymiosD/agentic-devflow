#!/usr/bin/env bash
# Agentic DevFlow installer — installs the adapter for a supported harness into a
# target project.
#
# Usage:
#   ./install.sh /path/to/your/project [--harness opencode|claude] [--lean]
#
#   --harness opencode|claude   pick the adapter explicitly
#                               (default: detect from the project; ask if unclear)
#   --lean                      skip the .devflow/workflow/skills reference copies
#
# Supported harnesses:
#   opencode   VERIFIED (v2.4.3) — the recommended adapter
#   claude     UNVERIFIED scaffold — installable, but not yet validated; you will
#              be asked to confirm that you know this before it is installed
#
# What it does:
#   - copies the adapter files for the chosen harness (agents, commands/skills)
#   - copies workflow contracts (+ canonical skills, unless --lean) into
#     .devflow/workflow/ so agents and commands have stable in-project paths
#   - creates runtime dirs (knowledge, specs, runs, local)
#   - appends the opt-in pointer to the harness instruction file (AGENTS.md for
#     OpenCode, CLAUDE.md for Claude); creates it if absent, never overwrites
#   - adds .gitignore entries for local/run state
#   - replaces legacy devflow-* command files with the current df-* set
#
# Config onboarding (.devflow/config.yaml) is deliberately NOT done here —
# run /df-start in the project and the init-project skill onboards from
# repository evidence, asking only what it cannot discover.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET=""
HARNESS=""
LEAN=false

for arg in "$@"; do
  case "$arg" in
    --lean) LEAN=true ;;
    --harness=*) HARNESS="${arg#--harness=}" ;;
    --harness) : ;;
    *) if [ -z "$TARGET" ]; then TARGET="$arg"; fi ;;
  esac
done
# allow "--harness opencode" (two-token form): the bare value was consumed as
# TARGET by the loop above only if TARGET was empty — recover it correctly
if [ "${1:-}" = "--harness" ] && [ -n "${2:-}" ]; then HARNESS="$2"; [ -n "${3:-}" ] && TARGET="$3"; fi

[ -n "$TARGET" ] || { echo "usage: $0 /path/to/your/project [--harness opencode|claude] [--lean]" >&2; exit 1; }
[ -d "$TARGET" ] || { echo "error: target project not found: $TARGET" >&2; exit 1; }
TARGET="$(cd "$TARGET" && pwd)"

# ---- harness detection (project evidence first, then CLI availability) -------
detect() {
  if [ -d "$TARGET/.opencode" ]; then echo "opencode"; return; fi
  if [ -d "$TARGET/.claude" ] || [ -f "$TARGET/CLAUDE.md" ]; then echo "claude"; return; fi
  if command -v opencode >/dev/null 2>&1; then echo "opencode"; return; fi
  if command -v claude >/dev/null 2>&1; then echo "claude"; return; fi
  echo "unknown"
}

DETECTED="$(detect)"
if [ -z "$HARNESS" ]; then
  case "$DETECTED" in
    opencode) HARNESS="opencode"; echo "detected OpenCode in project — installing the opencode adapter" ;;
    claude)   HARNESS="claude";   echo "detected Claude Code in project — installing the claude adapter" ;;
    *)
      HARNESS="opencode"
      if [ -t 0 ]; then
        echo "which harness does this project use?"
        echo "  1) opencode  (verified — recommended)"
        echo "  2) claude    (UNVERIFIED scaffold)"
        printf "choice [1]: "
        read -r ans || ans="1"
        [ "$ans" = "2" ] && HARNESS="claude"
      else
        echo "no harness detected and no TTY to ask — defaulting to opencode (verified); use --harness claude to override"
      fi
      ;;
  esac
fi

case "$HARNESS" in
  opencode|claude) ;;
  *) echo "error: unsupported harness '$HARNESS' (supported: opencode, claude)" >&2; exit 1 ;;
esac

# ---- unverified confirmation -------------------------------------------------
if [ "$HARNESS" = "claude" ]; then
  echo "NOTE: the Claude Code adapter is an UNVERIFIED scaffold (see docs/compatibility-matrix.md)."
  if [ -t 0 ] || [ "${DEVFLOW_ASSUME_YES:-}" = "1" ]; then
    printf "install it anyway? [y/N]: "
    if [ "${DEVFLOW_ASSUME_YES:-}" = "1" ]; then ans="y"; echo "y (DEVFLOW_ASSUME_YES=1)"; else read -r ans || ans="n"; fi
    case "$ans" in y|Y|yes) ;; *) echo "aborted — nothing installed"; exit 1 ;; esac
  else
    echo "aborted — non-interactive run; re-run with --harness opencode (verified), or interactively to confirm claude"
    exit 1
  fi
fi

command -v opencode >/dev/null 2>&1 || [ "$HARNESS" = "claude" ] || echo "warn: opencode not on PATH — install from https://opencode.ai first"

echo "installing Agentic DevFlow ($HARNESS adapter) into: $TARGET"

# ---- adapter files -----------------------------------------------------------
if [ "$HARNESS" = "opencode" ]; then
  mkdir -p "$TARGET/.opencode"
  rm -f "$TARGET/.opencode/commands/devflow-start.md" "$TARGET/.opencode/commands/devflow-resume.md" \
        "$TARGET/.opencode/commands/devflow-status.md" "$TARGET/.opencode/commands/devflow-next.md" \
        "$TARGET/.opencode/commands/devflow-pause.md" "$TARGET/.opencode/commands/devflow-done.md" \
        "$TARGET/.opencode/commands/devflow-sync-feedback.md"
  cp -R "$SCRIPT_DIR/adapters/opencode/agents"   "$TARGET/.opencode/agents"
  cp -R "$SCRIPT_DIR/adapters/opencode/commands" "$TARGET/.opencode/commands"
  cp -R "$SCRIPT_DIR/adapters/opencode/skills"   "$TARGET/.opencode/skills"
  POINTER="$SCRIPT_DIR/adapters/opencode/AGENTS-POINTER.md"
  INSTR="$TARGET/AGENTS.md"
else
  mkdir -p "$TARGET/.claude"
  cp -R "$SCRIPT_DIR/adapters/claude/agents" "$TARGET/.claude/agents"
  cp -R "$SCRIPT_DIR/adapters/claude/skills" "$TARGET/.claude/skills"
  POINTER="$SCRIPT_DIR/adapters/claude/CLAUDE-POINTER.md"
  INSTR="$TARGET/CLAUDE.md"
fi

# ---- workflow contracts ------------------------------------------------------
mkdir -p "$TARGET/.devflow"
cp -R "$SCRIPT_DIR/core/." "$TARGET/.devflow/workflow/"
if $LEAN; then
  echo "  (--lean) skipping .devflow/workflow/skills reference copies"
else
  cp -R "$SCRIPT_DIR/skills" "$TARGET/.devflow/workflow/skills"
fi

# ---- runtime dirs ------------------------------------------------------------
mkdir -p "$TARGET/.devflow/knowledge" "$TARGET/.devflow/specs" "$TARGET/.devflow/runs" "$TARGET/.devflow/local"

# ---- instruction-file pointer (append, never overwrite) ----------------------
if [ ! -f "$INSTR" ]; then
  cp "$POINTER" "$INSTR"
  echo "  created $(basename "$INSTR") with the opt-in pointer"
elif grep -q "DevFlow (opt-in workflow)" "$INSTR"; then
  echo "  $(basename "$INSTR") already carries the DevFlow pointer — left unchanged"
else
  cat "$POINTER" >> "$INSTR"
  echo "  appended the opt-in pointer to $(basename "$INSTR")"
fi

# ---- private runtime state out of version control ----------------------------
if ! grep -q "\.devflow/local/" "$TARGET/.gitignore" 2>/dev/null; then
  printf '.devflow/local/\n.devflow/runs/\n' >> "$TARGET/.gitignore"
  echo "  updated .gitignore"
fi

echo
echo "done. next steps:"
echo "  1. commit .devflow/ (except local/, runs/), the harness dir, and the pointer file"
if [ "$HARNESS" = "opencode" ]; then
  echo "  2. open opencode in the project and run: /df-start <your feature spec>"
else
  echo "  2. open claude in the project and invoke the DevFlow Start skill"
fi
echo "     (first run performs config onboarding from repository evidence)"
