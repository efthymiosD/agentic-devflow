# Sample Project

Minimal runnable project used by DevFlow's own acceptance tests (DV-02…DV-19; see docs/acceptance-tests.md).
Python stdlib only — no dependencies to install.

**State:** synced with the M5+ sandbox working clone (`~/IdeaProjects/devflow-sandbox/work/sample-shop`)
after the five acceptance-test features. `src/sample_shop.py` carries the accumulated
public API (apply_discount, remove_item, count_items, has_items — each shipped through a
separate DevFlow run), `src/cart.html` is the FEAT-006 cart summary screen built from the
owner-approved design, and `.devflow/specs/` holds the five approved specifications.
Run history and runtime state stay in the sandbox (git-ignored by design).

## Commands (also in `.devflow/config.yaml`)

```sh
python3 -m compileall -q src          # build check
python3 -m unittest discover -s tests # tests (26: backend + cart-screen structural)
open src/cart.html                    # view the cart summary screen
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
