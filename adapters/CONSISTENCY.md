# Adapter Consistency Checklist

Adapters are **checked-in copies** of canonical sources (plan §2: no generator until drift
becomes a demonstrated problem). This checklist keeps copies honest.

## Regeneration rules

| Adapter file | Canonical source | Difference allowed |
|---|---|---|
| `adapters/opencode/agents/*.md` body | `agents/<role>.md` | Provenance comment + installed-contract paths (`.devflow/workflow/…`) replacing repo-relative references; frontmatter added |
| `adapters/opencode/skills/*/SKILL.md` | `skills/<id>/SKILL.md` | `metadata: opencode/autoinvoke: false` prepended to frontmatter |
| `adapters/opencode/commands/*` | plan §4.2 + `core/orchestrator.md` | n/a (commands are adapter-native) |
| `adapters/claude/**` | `agents/`, `skills/`, plan §4.1 | UNVERIFIED scaffolds; Claude frontmatter (`name`/`description`/`tools`) |

## Drift check (run after any edit to core/, agents/, or skills/)

```sh
# Skill copies must differ from canonical ONLY by the two inserted autoinvoke lines
for id in $(ls skills); do
  diff <(sed '2,3d' adapters/opencode/skills/$id/SKILL.md) <(cat skills/$id/SKILL.md) > /dev/null \
    || echo "DRIFT: skill $id"
done

# Claude skills carry an UNVERIFIED marker until D-001 is reversed
grep -rL "UNVERIFIED" adapters/claude/ && echo "Remove UNVERIFIED markers only after Claude Code M0 passes"
```

## Rules

1. Never fix drift by hand-editing only the copy — fix `core/`/`agents/`/`skills/`, then
   regenerate the copy (including its allowed difference).
2. After regenerating, re-run the M0 spike tests that cover the changed contract.
3. Bump `version` in `core/skill-registry.yaml` when a skill's semantics change.
4. If a contract change cannot be expressed as copy + allowed difference, stop and record
   the deviation in `docs/decision-log.md` — that is the signal to consider a generator.
