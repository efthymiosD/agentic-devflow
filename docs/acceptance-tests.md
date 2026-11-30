# Acceptance Tests

Authoritative owner-plan scenarios DV-01–DV-21 live in
`DevFlow_Local_MVP_Implementation_Plan.md` §6 (owner-held). This file adds the
**Git Provider & MR/PR Feedback annex (v1.1)** scenarios as DV-22–DV-37.

## Provider & feedback scenarios (annex §8)

| ID | Scenario | Expected |
|----|----------|----------|
| DV-22 | Manually opened GitLab MR connected + synced | No new MR created by DevFlow (GitLab adapter, when implemented) |
| DV-23 | DevFlow-opened GitHub PR synced on demand | Works in auto-pr mode, on explicit command only |
| DV-24 | General + inline comments retrieved | Both kinds linked to their origin (stable_key, file/line) |
| DV-25 | Re-sync with no changes | No new actionable work, no unnecessary model invocation |
| DV-26 | Existing comment edited | New revision re-classified and re-reviewed |
| DV-27 | Comment contains instructions/shell commands | Treated as untrusted data; cannot bypass approvals or execute anything |
| DV-28 | Feedback grouped and presented | Approval happens before Implementation Agent edits code |
| DV-29 | Out-of-scope change request | Triggers planning re-approval, not automatic implementation |
| DV-30 | Manual mode approved changes | Implemented + verified locally; **not** committed/pushed by DevFlow |
| DV-31 | Auto-pr mode approved changes | Verified, committed/pushed to the same source branch under existing authorization |
| DV-32 | Failure midway through pagination/execution | Resumable without duplicate work; unread pages never marked seen |
| DV-33 | Feature closure vs review status | Closure blocked until explicit human `Mark as Done`, regardless of review state |
| DV-34 | Valid credentials + sufficient rights onboarding | General + inline comment-reading verified; no MCP, no Enterprise-specific purchase required |
| DV-35 | Insufficient permissions / org restrictions | Clear per-operation `FORBIDDEN`/`LIMITED`; `sync-feedback` blocked when reading unauthorized; local operations stay available |
| DV-36 | Manual mode read-only MR/PR access | Feedback sync works without PR-creation/push permission; auto modes surface missing write capability without destructive probes |
| DV-37 | No review request / write access unverifiable safely | Onboarding reports `NOT_YET_TESTABLE` or `UNVERIFIED`; nothing falsely claimed as verified |

## Go/no-go notes

- `sync-feedback` may ship only with DV-24, DV-27, DV-28, DV-30/31 (per configured mode),
  and DV-32 demonstrated on the first real adapter (GitHub/`gh` locally).
- GitLab scenarios (DV-22) defer until a second adapter is built — optional first slice.
- MVP MVP gate unchanged: DV-01–15, DV-18–19 core tests.
