---
name: DevFlow Status
description: Opt-in entry skill — read-only report of the active DevFlow run
disable-model-invocation: true
---

<!-- UNVERIFIED scaffold — mirrors adapters/opencode/commands/devflow-status.md. -->

Report DevFlow run status, read-only: run ID, feature, stage, current subtask, retry
count, Git branch/head/dirty, pending operation, outstanding approvals, and the next
expected owner action. If no active run exists, say exactly that and suggest DevFlow
Start. Change nothing; read no other runs' histories.
