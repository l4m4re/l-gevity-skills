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

Keep existing user changes safe. A clean repository is not a general precondition. Use the primary workspace for sequential work. A new mission, branch, agent, reviewer, or work package does not by itself justify another worktree. Create one only when independent concurrent work needs branch or filesystem isolation.

When isolation is needed, create the worktree as a direct child of `<primary-workspace>/.worktree/<meaningful-name>/`. Ensure `/.worktree/` is Git-ignored before creating it, keep it visible from the primary VS Code workspace, and in a devcontainer confirm the primary workspace path is on persistent host-backed storage. Do not nest `.worktree` directories. If the runtime cannot place a worktree there, use the primary workspace or another runtime that can.

Keep project data relative to the primary workspace wherever practical. Use `.local/<mission-id>/` for persistent private data and `.staging/<mission-id>/` for recoverable intermediate results; keep both outside disposable task worktrees when they must survive cleanup. Keep `/tmp` for immediately disposable files. Writes to `$HOME` are for global tool configuration, authentication, and required infrastructure. Before removing an Alchemy-created worktree, integrate its changes and preserve required results in the primary workspace. Clean obsolete worktrees instead of relocating them. Use `worktree_lifecycle.py` only for worktrees it can verify as owned, clean, and integrated.

Commit coherent progress to preserve recovery and history. Push to the active branch as part of the task when authorized. Never force-push or discard another contributor's work to make a workflow pass.

## Continuous mission steering

The shared owner-steer inbox is `.alchemy/incoming/<mission-id>/` in the primary workspace. Read it from that workspace even when an agent is working in a secondary worktree. Keep one original file per steer under the intended mission ID; leave a steer in the inbox and ask for routing if its mission is missing or ambiguous.

At each mission boundary, check for new files and compare their content digests with the mission's processing records before applying them. Classify each steer in context. Update the tracked mission document only to reflect the current objective, requirements, and constraints; update the remaining execution plan for one-time or iteration-level changes. Preserve the original steer verbatim under `.local/steering/<mission-id>/originals/` and record its digest, disposition, resulting mission change or reason for no change, and relevant commit under `.local/steering/<mission-id>/processed/`. Keep both outside the mission document. Once the original and processing record are persisted and the digest is verified, remove the input file from the inbox. Continue with the next useful step after processing clear steers; ask only when the steer is ambiguous or requires an authority the mission does not have. Make a final inbox check before declaring the mission complete.

Do not introduce a watcher or background service for the inbox. The coordinator performs these checks at the boundaries above and owns mission updates.

## Optional helpers

- scripts/init_workspace.py installs Claude Code or Codex agent definitions without overwriting user files.
- scripts/worktree_lifecycle.py manages a worktree when isolation is useful.
- scripts/record_evidence.py runs commands and saves their output when another contributor can reuse the result.

These helpers support the lead; none is a prerequisite for useful work.
