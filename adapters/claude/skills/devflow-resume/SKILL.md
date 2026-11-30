---
name: DevFlow Resume
description: Opt-in entry skill — resume the active DevFlow run from files in a new session
disable-model-invocation: true
---

<!-- UNVERIFIED scaffold — mirrors adapters/opencode/commands/devflow-resume.md. -->

Resume a DevFlow run from files only. Load `.devflow/config.yaml` and the run state,
reconcile Git branch/head/dirty and any pending operation against reality (retry only if
provably not executed; block if uncertain; never overwrite silently), present a short
state summary, and require owner confirmation before progressing. Automatic continuation
only when all reconciliation checks pass cleanly.

Arguments: $ARGUMENTS
