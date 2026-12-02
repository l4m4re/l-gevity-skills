# Alchemy maintenance backlog

## Completed

- **M1 — Persistent Goal mission lifecycle:** complete; see
  [m1-goal-lifecycle](../.alchemy/missions/m1-goal-lifecycle.md).
- **M2 — Execution and review efficiency:** complete on
  `feat/worktree-lifecycle`. The orchestration guide now reuses only exact,
  repeat-safe, read-only checks with stable inputs, keeps substantive review
  independent, and compares new scientific questions with relevant prior
  dispositions. The focused suites pass (22 performance tests and 32 lifecycle
  tests), and the independent review passed. The full skill validator stops at
  a stale scenario transcript because the Claude Code CLI is unavailable.

## Remaining

- **M3 — STPT knowledge-index performance:** consumer-specific; the STPT
  campaign mission owns this work. No generic Alchemy change is pending.
- **M4 — Autonomous scientific literature discovery:** in progress; the generic
  procedure and its pins are being added to the Alchemy `alchemy` skill. The
  STPT campaign owns consumer-specific source/archive rules, the end-to-end
  demonstration, and combined verification.
- Project-specific installation, index, and domain work belongs to the
  consuming repository's mission, not this library backlog.
