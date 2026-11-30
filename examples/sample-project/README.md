# Sample Project

Minimal runnable project used by DevFlow's own acceptance tests (plan §6, DV-02…DV-19).
Python stdlib only — no dependencies to install.

## Commands (also in `.devflow/config.yaml`)

```sh
python3 -m compileall -q src          # build check
python3 -m unittest discover -s tests # tests
```

## DevFlow installation state

- `AGENTS.md` — contains the DevFlow opt-in pointer only (simulates an existing project
  where you append, not overwrite).
- `.devflow/config.yaml` — team config checked in; `runs/` and `local/` are git-ignored.
- `.opencode/` — **not committed here on purpose.** Before running a DevFlow acceptance
  test, copy the adapter in:

```sh
cp -R ../../adapters/opencode/agents   .opencode/agents
cp -R ../../adapters/opencode/commands .opencode/commands
cp -R ../../adapters/opencode/skills   .opencode/skills
mkdir -p .devflow && cp -R ../../core/. .devflow/workflow/
```

This keeps the sample small and exercises the documented install path each time.
