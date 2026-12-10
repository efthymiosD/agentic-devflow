# Decision Log

| ID | Date | Decision | Rationale | Consequences |
|----|------|----------|-----------|--------------|
| D-001 | 2026-11-30 | Harness order swapped to **OpenCode-first** | Claude Code is not installed on this machine (`claude` not found); OpenCode v2.4.3 passed all M0 checks | Claude adapter ships as scaffolding marked UNVERIFIED in `docs/compatibility-matrix.md`; DV-21 cross-harness test deferred until Claude Code is installed |
| D-002 | 2026-11-30 | OpenCode entry points are **commands** (`/devflow-*`); workflow skills use `autoinvoke: false` | Verified: commands expand headlessly; hidden skills load by explicit ID; ordinary sessions stay clean (M0-T6) | DV-01 covered by verified mechanism, not prose hope |
| D-003 | 2026-11-30 | Subagent tool restrictions enforced via OpenCode **permissions rules** (e.g. `shell: deny` for planner/reviewer) | M0-T4 proved hard enforcement, not prompt-level | Adapters carry real permission lists; prompt prose is defense-in-depth only |
| D-004 | 2026-11-30 | **Local-only until full implementation and owner approval** | Owner instruction 2026-11-30 | No GitHub remotes, no pushes, no publishing; all repos local Git only |
| D-005 | 2026-11-30 | M0 spike repo kept at `~/IdeaProjects/devflow-m0-spike` (disposable) | Reproducible M0 evidence; separate from framework repo | May be deleted after M1 test fixtures absorb its coverage |
| D-006 | 2026-11-30 | Do **not** rely on named-session creation via `-s` with arbitrary IDs | v2.4.3 rejects non-`ses` IDs despite help text | State durability relies on `.devflow/` files, not harness session features — which the plan requires anyway |
| D-007 | 2026-11-30 | **Git Provider & MR/PR Feedback annex adopted** (v1.1) as incremental amendment | Owner instruction; provider-agnostic contract, on-demand sync, untrusted-comment safety, per-operation permission statuses | See `core/git-provider-contract.md`, `skills/feedback-sync`, `/devflow-sync-feedback`, `docs/acceptance-tests.md` (DV-22–37); annex archived at `docs/annex-git-provider-and-mr-feedback.md` |
| D-008 | 2026-11-30 | First real provider adapter: **GitHub via `gh` CLI** | `gh` 2.103.3 installed locally; `glab` absent; annex permits one adapter in the first vertical slice | GitLab/`glab` deferred (DV-22 blocked until second adapter); normalized models stay provider-neutral so nothing downstream assumes GitHub |
| D-009 | 2026-11-30 | Delivery mode stays configured at top level `delivery:`; annex `git.delivery_mode` satisfied by that key | Avoid two sources of truth for the same setting | `feedback.sync_trigger` remains orthogonal (`manual` = on-demand); `NO_REVIEW_REQUEST` rule unaffected |
| D-010 | 2026-12-08 | M5 vertical slice runs against a **local bare-repo remote + file-backed review store** (sandbox provider adapter, test fixture) | Owner's local-only rule blocks github.com/`gh` until full implementation + approval; delivery/feedback mechanics must still be tested for real | Sandbox is explicitly NOT a supported production provider; GitHub/`gh` stays the first production adapter (D-008) and activates only after owner approval |
| D-011 | 2026-12-10 | **Second-harness adapter check (DV-21) postponed out of the MVP** | Owner instruction; the Claude adapter remains scaffolded + UNVERIFIED | DV-21 defers to a post-MVP acceptance pass; real-`gh` smoke test remains gated separately on the local-only rule (D-004/D-010) |
| D-012 | 2026-12-10 | **Product/repo naming: product "Agentic DevFlow" (short "DevFlow"), repo `agentic-devflow`** | Owner decision after brainstorm; category+differentiator naming (agentic = how, devflow = what); avoids the 10x benchmark-oversell problem | README/docs naming sweep applied; LICENSE = Apache-2.0 (© Efthymios D., 2026) |
| D-013 | 2026-12-10 | **Local-only rule (D-004) superseded for the framework publication** | Owner directed publishing the framework to github.com/efthymiosD (DV-20 pass); DV-20 protocol applies: draft → owner approval of final content + destination → publish → verify URL | Publish approval recorded as APPR-PUBLISH-1 against the content hash; scope: the `devflow` framework repo only — sandbox project/remote remain local |

## Deliberate omissions (per plan §7)

- No custom CLI in MVP; no parallel worktrees; no model/provider/reasoning overrides.
- Full-auto delivery (DV-16/17) is not advertised until kill tests pass in a sandbox remote.
- Publishing integrations require explicit owner approval per publish.
