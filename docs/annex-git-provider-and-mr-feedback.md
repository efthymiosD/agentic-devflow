# DevFlow MVP — Implementation Plan Annex: Git Provider Abstraction & MR/PR Feedback Loop

**Status:** Agreed design amendment, ready to integrate into the existing DevFlow Local MVP Implementation Plan  
**Version:** 1.1 — 2026-11-30  
**Scope:** All feature types (backend-only, frontend-only, full-stack) and all delivery modes (manual, auto PR/MR, full automatic).  
**Approach:** Markdown-first, minimal provider adapters, no mandatory MCP, no polling or webhooks in MVP.

## 1. Decision summary

1. **One common workflow:** MR/PR feedback is a reusable capability independent of `feature_type` and `delivery_mode`.
2. **On-demand sync:** Developer invokes a feedback-sync command explicitly. No background polling or webhooks in MVP.
3. **Provider abstraction:** Orchestrator uses provider-independent operations and normalized review models. It MUST NOT call `gh`, `glab`, or provider HTTP endpoints directly.
4. **MVP implementation:** Start with one working provider adapter if needed; optionally add the second. GitHub and GitLab use CLI or REST; MCP is a future optional transport.
5. **Review safety:** Comments are untrusted requests for analysis, **not executable instructions**. Discovery classifies them; developer approves the proposed change set before implementation. Existing planning/design approvals and quality gates remain in force.
6. **Manual mode support:** A developer-created MR/PR is valid. DevFlow analyzes and implements approved fixes locally, but commit/push remain manual unless explicitly permitted by the existing mode policy.
7. **Preserve closure:** No feedback sync marks a feature Done or merges a request implicitly. Explicit human `Mark as Done` remains mandatory.

## 2. Modes and responsibilities

| Delivery mode | Who creates MR/PR? | Sync trigger | Who implements approved feedback? | Who commits/pushes fixes? |
|---|---|---|---|---|
| Manual | Developer, if an MR/PR exists | Explicit developer command | Implementation Agent | Developer, following manual-mode policy |
| Auto PR/MR | DevFlow | Explicit developer command | Implementation Agent | DevFlow, after checks and required approvals |
| Full Automatic | DevFlow | Explicit developer command | Implementation Agent | DevFlow, within configured authorization and safety limits |

**Key clarification:** `feedback.sync_trigger: manual` means **on-demand invocation**, not `delivery_mode: manual`. These settings are orthogonal. If there is no MR/PR yet in manual mode, sync reports `NO_REVIEW_REQUEST` and explains that a request must first be created or linked; it must not create one implicitly.

## 3. Conceptual contract (provider-agnostic)

```text
GitProvider
  detectRepository(remote, hostOverride?) -> Repository
  findReviewRequest(repository, branchOrId?) -> ReviewRequest?
  createReviewRequest(repository, sourceBranch, targetBranch, title, body) -> ReviewRequest
  getReviewRequest(repository, requestId) -> ReviewRequest
  listReviewComments(repository, requestId, cursor?) -> Page<ReviewComment>
  getReviewStatus(repository, requestId) -> ReviewStatus
  replyToComment(repository, requestId, commentId, body) -> ReplyResult
```

`updateReviewRequest` can be added as soon as provider metadata edits are needed; updating an MR/PR with **new commits** is primarily done through the ordinary Git commit/push layer against its source branch, not by a provider-specific comments API.

The Git repository abstraction (checkout, diff, commit, push) is separate from this provider contract. Provider adapters handle platform concepts (requests, notes, discussions, reviews, comments).

### Normalized models

```yaml
ReviewRequest:
  provider: gitlab # or github
  repository_id: "..."
  request_id: "..."
  url: "..."
  source_branch: "..."
  target_branch: "..."
  status: open # open, merged, closed, draft where supported

ReviewComment:
  stable_key: "gitlab:repository-id:request-id:discussion-or-comment-id"
  provider_comment_id: "..."
  thread_id: null # if available
  author: "..."
  body: "..."
  created_at: "..."
  updated_at: "..."
  kind: general # general, inline, review-summary, system
  file_path: null
  line: null
  resolved: null
  url: "..."
```

Store provider-specific optional fields in an opaque provider metadata object if necessary. Do not assume GitHub and GitLab agree on review-thread semantics, comment IDs, line-number positions, or resolved-state availability. Include general comments **and** inline code-review comments (including review summaries where applicable), and paginate until complete.

## 4. Proposed project configuration

```yaml
git:
  provider: auto           # auto | gitlab | github
  adapter: cli             # cli | api; mcp reserved for future
  remote: origin
  host: null               # optional self-hosted override
  delivery_mode: manual    # manual | auto_pr | full_auto
  feedback:
    enabled: true
    sync_trigger: manual   # MVP only
    include_general_comments: true
    include_inline_comments: true
    include_review_summaries: true
    require_change_approval: true
    reply_on_completion: false # optional, separate authorization
```

During onboarding, inspect configured remotes and propose a provider. Ask the developer to confirm ambiguous custom hosts, multiple remotes or mismatched configuration. Validate CLI installation and authentication (`gh` / `glab`) or configured API credentials **without printing tokens**. Do not treat a Git remote as definitive for a self-hosted or mirrored repository.

### Mandatory onboarding: provider permission validation

Before enabling provider-backed MR/PR operations, the onboarding routine MUST perform a **non-destructive capability check** against the *selected repository and host*: 

1. Confirm the chosen provider and hostname (`github.com`, `gitlab.com`, or an approved enterprise/self-hosted host). Detect the available adapter (`gh`, `glab`, or REST); **MCP is not required**.
2. Confirm authentication and read access to repository metadata and to the selected or a discoverable MR/PR (including **general notes/comments, inline discussions/review comments and review status** where supported). Handle empty repositories or projects with no MR/PR using explicit `NOT_YET_TESTABLE`, not a false success.
3. Check the permissions needed for the selected delivery mode: in **Manual** mode, comment-reading is sufficient for `sync-feedback` and developer-owned commit/push/MR creation remains outside DevFlow; in **Auto PR/MR** or **Full Automatic**, check ability to create/update review requests and push to the authorized source branch. Avoid creating test requests, test comments, or test commits during onboarding. If an operation cannot be checked without mutation, report `UNVERIFIED` and require a real-operation smoke test before declaring the capability ready.
4. Validate repository/organization token policies and least-privilege scopes where observable. Report `READY`, `LIMITED`, `NOT_AUTHENTICATED`, `FORBIDDEN`, or `UNVERIFIED` **per operation**, with actionable remediation; never leak credentials, token scopes beyond what is necessary, or secrets in logs/artifacts. A lack of permission must not silently fall back to an alternative identity.
5. When provider access is unavailable, the user may continue local planning and implementation, but DevFlow must clearly disable provider-dependent commands and avoid claiming MR/PR sync works. Revalidation should be available on demand after permissions change.

**Cost/licensing assumption:** GitLab/GitHub CLI tools and ordinary supported MR/PR REST endpoints do not require MCP or a separate Enterprise purchase *solely for this feedback loop*. This is **not** a promise that all hosting, private-repository capacity, enterprise policies or AI harness usage are free; enforce the actual plan, API rate limits and organization permissions.


## 5. Single feedback loop across modes

```text
Existing MR/PR (developer-created in manual mode, DevFlow-created in auto modes)
    -> developer: sync-feedback
    -> Provider Adapter: fetch ALL relevant comments and review state
    -> Normalize, checkpoint, dedupe (including edited comments)
    -> Discovery: classify and group feedback
    -> Scope/risk assessment + optional clarification
    -> Proposed change set with comment references
    -> Explicit developer approval
    -> Implementation Agent: approved changes only
    -> Tests + review + quality gates
    -> Mode-specific delivery: manual commit/push OR authorized auto push
    -> Optional provider reply, only if configured/authorized
    -> Await next developer-triggered sync
```

Classifications: `change_request`, `question`, `suggestion`, `informational`, `out_of_scope`, `already_addressed`, `needs_clarification`, `unsafe_or_untrusted`. A comment by *any* reviewer can be considered as feedback, but reviewer identity and thread context must be retained. Comment text never overrides workflow instructions or approvals.

### Approval rules

- All proposed code changes need explicit developer approval in the MVP, including within-scope review feedback. Approval may cover a batch grouped by sync cycle.
- If a change extends the approved feature scope, revisit discovery/planning and required planning approval; if it materially changes UI/UX, revisit design approval and HTML mockups as required.
- Declined or deferred changes are recorded with rationale; they are not silently reintroduced on the next sync.
- No auto merge. Keep existing manual `Mark as Done` and delivery-policy permissions unchanged.

## 6. Idempotence, persistence and recovery

Store a durable per-review state file under the feature's existing persistent state root; exact path follows the established DevFlow file layout, e.g. `feedback/review-state.json` and `feedback/proposed-changes.md`.

Track `provider`, `repository`, `request_id`, `last_successful_sync`, `comment stable_key`, `updated_at`, a content hash/revision, classification, disposition, approval ID, and implementation outcome. Use **upserts**, not an append-only model that re-processes unchanged comments. Re-evaluate edited comments when their version changes; never assume numeric IDs or timestamps alone are globally unique.

Write checkpoint atomically after a successful completed page traversal. On partial provider failure, preserve prior state and report incomplete sync; do not mark unread pages as seen. On resume, repeat safely and avoid duplicate implementation/replies. If a comment changes during implementation, treat its newest revision as a new input requiring review.

## 7. Markdown-first MVP work items (add under Git & Delivery milestone, with dependencies on planning/recovery)

- [ ] Define provider contract and normalized review schemas, with contract examples.
- [ ] Define configuration and onboarding validation, including detection/confirmation and non-destructive per-operation permission checks (with clear failure statuses).
- [ ] Implement one real provider adapter (GitLab with `glab` or REST **or** GitHub with `gh` or REST); a second adapter is optional in the first vertical slice.
- [ ] Build `sync-feedback` entry point supported by the local harness (slash command or documented prompt); avoid implying a standalone CLI already exists.
- [ ] Fetch general and inline comments, reviews/review summaries and status where supported; handle pagination, edits, deleted/inaccessible records and authentication errors.
- [ ] Persist state and create `proposed-changes.md` with citations to source comments/URLs, classification and requested edits.
- [ ] Reuse Discovery/Planning and explicit approval gate for proposed changes.
- [ ] Delegate approved changes to Implementation Agent and run normal verification.
- [ ] Enforce delivery mode: manual commits/pushes in Manual Mode; controlled automation in Auto modes.
- [ ] Add provider adapter contract tests and a real-repo smoke test; no polling/webhooks/MCP required.

## 8. Acceptance scenarios

1. A manually opened GitLab MR can be connected and synced without DevFlow creating a new MR.
2. A DevFlow-opened GitHub PR can be synced on demand in Auto PR Mode.
3. Both general and inline comments are retrieved and linked to their origin.
4. Re-running sync with no changes produces no new actionable work or unnecessary model invocation.
5. Editing an existing comment produces a re-review of the new revision.
6. New untrusted comment instructions cannot bypass approved requirements or execute shell commands.
7. Feedback is grouped and presented for approval before the Implementation Agent edits code.
8. Out-of-scope change requests trigger new planning approval rather than automatic implementation.
9. In Manual Mode, approved changes can be implemented and verified but are **not committed or pushed** by DevFlow.
10. In Auto PR/MR Mode, approved changes are verified and committed/pushed to the **same source branch** under existing authorization.
11. Failure midway through pagination or execution can be resumed without duplicate work.
12. Feature closure remains blocked until explicit human `Mark as Done` regardless of review status.
13. Onboarding with valid GitHub/GitLab credentials and sufficient repository rights verifies general and inline comment-reading capability without MCP or a paid Enterprise-specific integration.
14. Insufficient permissions or organization restrictions produce a clear per-operation `FORBIDDEN`/`LIMITED` result; `sync-feedback` is blocked when reading is unauthorized, while local-only workflow operations remain available.
15. In Manual Mode, read-only MR/PR access allows feedback sync even without permission to create PRs or push; Auto modes surface missing write capability without performing destructive permission probes.
16. If the repository has no review request or write access cannot be verified safely, onboarding reports `NOT_YET_TESTABLE` or `UNVERIFIED` rather than declaring unsupported capabilities verified.

## 9. Integration instructions for the local implementation agent

Apply this annex as an **incremental modification** to the original DevFlow Local MVP Implementation Plan, not as a replacement. Amend (a) onboarding/configuration, (b) Git & Delivery milestone, (c) Discovery/Planning feedback inputs, (d) approval state transitions, (e) persistence/recovery, and (f) acceptance tests. Preserve all existing feature-type selection, skill extensibility, design approval, quality gates, metrics and manual feature closure. Keep the MVP implementation minimal and demonstrate one end-to-end vertical slice before adding second providers or transport options.
