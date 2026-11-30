# Sample project instructions (pre-existing rules preserved; DevFlow pointer appended)

- Keep the public API of `src/sample_shop.py` backward compatible.
- Tests live in `tests/` and use stdlib unittest.

## DevFlow (opt-in workflow)

DevFlow is optional. Do not automatically initialize or resume a DevFlow run in ordinary
sessions. Only when the user explicitly invokes a `/devflow-*` command or requests the
DevFlow workflow, read `.devflow/config.yaml` and the orchestration instructions at
`.devflow/workflow/orchestrator.md`, then operate as the DevFlow Orchestrator for the
active run — reading only that run's state and referenced artifacts.

Plain coding requests use the normal project instructions above; DevFlow documents, run
state, and feature history stay unloaded in ordinary sessions.
