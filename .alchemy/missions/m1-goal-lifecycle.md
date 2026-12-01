# M1 — Persistent Goal mission lifecycle

Mission ID: `m1-goal-lifecycle`
Status: Complete
Source branch: `feat/worktree-lifecycle`
Baseline: `f247947c6e73edcd7a6336f71e41724e52434119`

## Current mission

Implement a minimal persistent mission lifecycle and idempotent human-steering
mechanism for long-running Alchemy Goals in `l4m4re/l-gevity-skills`.

In scope: tracked campaign mission documents; separation of campaign intent,
iteration objective, and execution plan; steering classification and replay
handling; current checkpoint resume; applicable Alchemy skills, documentation,
and supported adapters; focused deterministic tests; independent review;
preservation of the existing worktree lifecycle.

Out of scope: M2, M3, M4, and R1 in
[maintenance-backlog.md](../../.documentation/maintenance-backlog.md),
STPT research, HA-core, Growatt firmware, production systems, and GitHub
Actions.

## Constraints and permissions

- Keep the implementation minimal and reuse existing Alchemy infrastructure.
- Use the current workspace by default; do not create a worktree solely for
  mission management or read-only review.
- Add no database, service, approval workflow, or administrative review package.
- Do not open a new pull request. Updating an existing upstream draft is
  authorized only if a matching draft exists.
- Commit and push the verified implementation to the fork branch.

## Execution policy

Use the normal Alchemy orchestration workflow. The lead owns mission updates;
agents read the current mission and return evidence. Keep iteration plans,
hand-offs, and evidence in the existing ignored `.alchemy/runs/` area, with
references to this file instead of copied mission text. Preserve existing
worktree ownership and cleanup safety checks.

## Completion and escalation

Complete when M1 behavior is implemented, focused tests pass, an independent
review of the actual diff has no unresolved relevant findings, and the change
is committed and pushed to `l4m4re/l-gevity-skills:feat/worktree-lifecycle`.
Update a matching existing upstream draft only; if none exists, report that
fact and do not create one. Stop after M1. Escalate only if an unmet acceptance
condition requires a new scope decision or an unsafe/unverifiable operation.

## Effective decisions

- D1: The tracked campaign mission is the current durable source for campaign
  intent and persistent steering; ignored run records are iteration history.
- D2: Human steering is classified as persistent, one-time, or iteration-only.
  Replayed or already-reflected steering is a no-op; superseded constraints
  remain historical and are not active.
- D3: M2, M3, M4, and R1 remain deferred to the separate backlog document.

## One-time actions

| ID | Action | State | Acceptance evidence |
| --- | --- | --- | --- |
| A1 | Implement and verify M1, then commit and push the branch | Complete | 32 lifecycle tests; 124 installer checks; independent review PASS; `03e1c50` pushed to fork |

## Steering history

| Event key | Scope | State | Effect | Supersedes |
| --- | --- | --- | --- | --- |
| `sha256:610c44eeb8ac777024d16f5107823701c09d1826e3ba9cc3ec179c02282bd108` | Persistent | Applied | Initial M1 mission and constraints | None |

## Latest checkpoint

- Iteration: M1 implementation.
- Verified: fork branch and baseline matched `f247947c` at start; working tree
  was clean.
- Completed: tracked mission and backlog added; Alchemy, orchestration, and
  applicable adapters updated; simulated Codex resume/lifecycle scenario
  passes. The independent review passed with no findings. The worktree suite
  passed 32 tests and installer suite passed 124 checks. The skill validator
  passed checks preceding transcript freshness, then stopped because a Claude
  scenario transcript is stale; the `claude` CLI is unavailable to re-record it.
- Verified commit: `03e1c50` is on `l4m4re/l-gevity-skills:feat/worktree-lifecycle`.
- Remaining: none within M1. No matching open upstream draft was found; no PR
  was created or modified.
- Next action: none.
