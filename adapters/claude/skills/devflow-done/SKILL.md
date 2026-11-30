---
name: DevFlow Done
description: Human Mark as Done — the only way to close a DevFlow feature (owner action)
disable-model-invocation: true
---

<!-- UNVERIFIED scaffold — mirrors adapters/opencode/commands/devflow-done.md. -->

`Mark as Done` — explicit human feature closure; this owner-invoked skill IS the
acceptance event. Preconditions: stage `AWAITING_FEATURE_ACCEPTANCE`, integrated build +
mandatory checks PASS, all subtasks accepted. If preconditions fail, state what is
missing and close nothing. Otherwise record the approval event, transition to DONE,
compute Feature Delivery Time (pauses included), produce the Feature Technical
Completion Report, and offer optional knowledge update / documentation / publish steps
— each only on owner request.
