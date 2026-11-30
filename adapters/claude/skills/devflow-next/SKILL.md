---
name: DevFlow Next
description: Owner progression event — advance past the accepted, committed subtask
disable-model-invocation: true
---

<!-- UNVERIFIED scaffold — mirrors adapters/opencode/commands/devflow-next.md. -->

Owner progression event. Verify the owner's commit happened, rerun affected checks if
the owner edited code after verification, confirm subtask acceptance is recorded, then
advance to the next subtask or to FINAL_VERIFYING after the last one. If acceptance is
missing, do not advance — state exactly what is outstanding. Never infer or self-issue
this progression.
