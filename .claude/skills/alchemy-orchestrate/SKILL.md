---
name: alchemy-orchestrate
description: >-
  Helps coordinate delegated work and independent review. Use when parallel
  work has real value, another agent should review consequential changes, or
  the lead needs to integrate agent results. The coordinating agent keeps
  ordinary judgment and owns the goal.
---

# Alchemy Orchestrate

The lead remains responsible for the goal and its outcome. Use the smallest team that helps.

## Delegate

One agent is usually enough. Add agents when work can proceed independently or a separate reviewer improves confidence. Give an agent a clear objective, the context it needs, and specific file ownership when several people may edit the same workspace.

Coordinate through normal agent messages and readable notes. A plan, JSON handoff, usage ledger, clean-tree check, or machine gate is not required. Let the agent report useful findings, changes, commands run, and open questions in its own words.

The lead reads the substantive result and the changed files, resolves conflicts, and decides what to integrate. Do not accept a scientific claim merely because an agent or script returned success. Use independent review for consequential derivations, Theory changes, and important implementation changes.

## Workspaces and Git

Keep existing user changes safe. A clean repository is not a general precondition. Use the current workspace for sequential work; use a worktree when concurrent edits or isolation make it worthwhile.

Commit coherent progress to preserve recovery and history. Push to the active branch as part of the task when authorized. Never force-push or discard another contributor's work to make a workflow pass.

## Optional helpers

- scripts/init_workspace.py installs Claude Code or Codex agent definitions without overwriting user files.
- scripts/worktree_lifecycle.py manages a worktree when isolation is useful.
- scripts/record_evidence.py runs commands and saves their output when another contributor can reuse the result.

These helpers support the lead; none is a prerequisite for useful work.
