# Agentic DevFlow

**Agentic DevFlow** ("DevFlow") is a reusable, harness-native AI software delivery
framework: an AI orchestrator delegates to planning, implementation, review, and design
subagents under explicit human approval gates. Sessions are disposable; approved
requirements, project knowledge, verification evidence and workflow state are persistent.
Humans own final acceptance; skills and agents do not silently override it.

**Status:** M0 (harness validation spike) ✅ · M1 (core contracts, skills, adapters, example) ✅ ·
M2–M5 exercised live across six features (manual, auto-pr, feedback loop, kill tests, design gate,
analyzer gate). Governing specification is owner-held:
`DevFlow_Local_MVP_Implementation_Plan.md` (2026-11-30).

- `docs/compatibility-matrix.md` — what the local harness actually supports, verified
- `docs/decision-log.md` — final choices, including deliberate omissions
- `docs/adoption-guide.md` — install DevFlow into a project (OpenCode)
- `docs/acceptance-tests.md` — DV-scenario results (DV-01…15, 18–19, 24–28, 30–32 live)

Licensed under the Apache License, Version 2.0 (see `LICENSE`).
