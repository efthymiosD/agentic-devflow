---
name: DevFlow Start
description: Opt-in entry skill — start a DevFlow feature run (manual invocation only)
disable-model-invocation: true
---

<!-- UNVERIFIED scaffold — mirrors adapters/opencode/commands/devflow-start.md. -->

Start a DevFlow feature run. Read `.devflow/config.yaml` (if missing, run onboarding
first and stop for owner confirmation). Read `.devflow/workflow/orchestrator.md` and
`workflow-policy.md`, store the specification under `.devflow/specs/` with a content
hash, create the run `state.json` (stage NEW), and begin intake. Follow the state
machine; delegate planning to the `devflow-planner` agent; require explicit owner plan
approval before any production code. Record the feature start timestamp.

Arguments: $ARGUMENTS
