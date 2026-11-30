<!-- UNVERIFIED scaffold — see README.md in this directory -->

## DevFlow (opt-in workflow)

DevFlow is optional. Do not automatically initialize or resume a DevFlow run in ordinary
sessions. Only when the user explicitly invokes a DevFlow skill or requests its workflow,
read `.devflow/config.yaml` and the relevant DevFlow orchestration instructions at
`.devflow/workflow/orchestrator.md`. For an active run, read only the selected run state
and referenced artifacts. Plain coding requests use the normal project instructions.
