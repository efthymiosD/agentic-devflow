#!/usr/bin/env bash
# Agentic DevFlow installer — installs the OpenCode adapter into a target project.
#
# Usage:
#   ./install.sh /path/to/your/project [--lean]
#
#   --lean   skip the .devflow/workflow/skills reference copies (rely on the
#            skill-tool copies in .opencode/skills; smaller, no duplication)
#
# What it does:
#   - copies the verified OpenCode adapter (agents, commands, skills)
#   - copies workflow contracts (+ canonical skills, unless --lean) into
#     .devflow/workflow/ so agents and commands have stable in-project paths
#   - creates runtime dirs (knowledge, specs, runs, local)
#   - appends the opt-in pointer to AGENTS.md (creates it if absent; never
#     overwrites existing content)
#   - adds .gitignore entries for local/run state
#   - replaces legacy devflow-* command files with the current df-* set
#
# Config onboarding (.devflow/config.yaml) is deliberately NOT done here —
# run /df-start in the project and the init-project skill onboards from
# repository evidence, asking only what it cannot discover.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-}"
LEAN=false
[[ "${2:-}" == "--lean" || "${1:-}" == "--lean" ]] && LEAN=true
if [ "$TARGET" = "--lean" ] || [ -z "$TARGET" ]; then
  echo "usage: $0 /path/to/your/project [--lean]" >&2
  exit 1
fi
if $LEAN && [ "$2" == "--lean" ]; then TARGET="$1"; fi

[ -d "$TARGET" ] || { echo "error: target project not found: $TARGET" >&2; exit 1; }
TARGET="$(cd "$TARGET" && pwd)"

command -v opencode >/dev/null 2>&1 || echo "warn: opencode not on PATH — install from https://opencode.ai first"

echo "installing Agentic DevFlow into: $TARGET"

# adapter (harness-discoverable)
mkdir -p "$TARGET/.opencode"
rm -f "$TARGET/.opencode/commands/devflow-start.md" "$TARGET/.opencode/commands/devflow-resume.md" \
      "$TARGET/.opencode/commands/devflow-status.md" "$TARGET/.opencode/commands/devflow-next.md" \
      "$TARGET/.opencode/commands/devflow-pause.md" "$TARGET/.opencode/commands/devflow-done.md" \
      "$TARGET/.opencode/commands/devflow-sync-feedback.md"
cp -R "$SCRIPT_DIR/adapters/opencode/agents"   "$TARGET/.opencode/agents"
cp -R "$SCRIPT_DIR/adapters/opencode/commands" "$TARGET/.opencode/commands"
cp -R "$SCRIPT_DIR/adapters/opencode/skills"   "$TARGET/.opencode/skills"

# workflow contracts (stable in-project paths)
mkdir -p "$TARGET/.devflow"
cp -R "$SCRIPT_DIR/core/." "$TARGET/.devflow/workflow/"
if $LEAN; then
  echo "  (--lean) skipping .devflow/workflow/skills reference copies"
else
  cp -R "$SCRIPT_DIR/skills" "$TARGET/.devflow/workflow/skills"
fi

# runtime dirs
mkdir -p "$TARGET/.devflow/knowledge" "$TARGET/.devflow/specs" "$TARGET/.devflow/runs" "$TARGET/.devflow/local"

# opt-in pointer (append, never overwrite)
POINTER="$SCRIPT_DIR/adapters/opencode/AGENTS-POINTER.md"
if [ ! -f "$TARGET/AGENTS.md" ]; then
  cp "$POINTER" "$TARGET/AGENTS.md"
  echo "  created AGENTS.md with the opt-in pointer"
elif grep -q "DevFlow (opt-in workflow)" "$TARGET/AGENTS.md"; then
  echo "  AGENTS.md already carries the DevFlow pointer — left unchanged"
else
  cat "$POINTER" >> "$TARGET/AGENTS.md"
  echo "  appended the opt-in pointer to AGENTS.md"
fi

# private runtime state out of version control
if ! grep -q "\.devflow/local/" "$TARGET/.gitignore" 2>/dev/null; then
  printf '.devflow/local/\n.devflow/runs/\n' >> "$TARGET/.gitignore"
  echo "  updated .gitignore"
fi

echo
echo "done. next steps:"
echo "  1. commit .devflow/ (except local/, runs/), .opencode/, and AGENTS.md"
echo "  2. open opencode in the project and run: /df-start <your feature spec>"
echo "     (first run performs config onboarding from repository evidence)"
