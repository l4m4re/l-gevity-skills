# M5 — Workspace locality and continuous steering

Mission ID: `m5-workspace-locality-steering`
Status: Active

## Objective

Make the primary workspace the normal execution and persistence location,
reserve additional Git worktrees for justified concurrent isolation, and make
owner-steer intake part of every active mission boundary.

## Constraints

- Extend the current Alchemy skills, adapters, and worktree lifecycle helper.
- Keep original steers and processing provenance outside the mission definition.
- Do not add a workspace manager, watcher, service, mission registry, or new
  steering subsystem.
- Do not modify or execute the STPT research missions as part of this work.
- Verify the worktree-path contract, skill mirror, consumer installation, and
  the changed STPT instructions; complete an independent bounded review.
- Commit and push through the existing Alchemy and STPT branches.

## Current decisions

- Shared owner steers use `.alchemy/incoming/<mission-id>/` in the primary
  workspace.
- Persistent private project state belongs under `.local/<mission-id>/`;
  recoverable intermediate results belong under `.staging/<mission-id>/`.
- Original steers and processing provenance are separate persistent records
  under `.local/steering/<mission-id>/`; mission files retain only the current
  coherent objectives, requirements, and constraints.

## Next action

Implement and verify these contracts in the shared Alchemy source and the STPT
consumer integration, then review and publish the changes.
