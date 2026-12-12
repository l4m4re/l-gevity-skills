# Orchestration: coordinate when it helps

One agent is usually enough. Delegate when work is independent or a separate reviewer adds useful assurance. Give agents a clear objective, context, and file ownership where edits could overlap.

The coordinating agent reads results, checks the actual work, resolves conflicts, and owns integration. Messages or readable notes are enough; there is no required plan, budget, handoff schema, or clean-worktree gate.

Use a worktree only when independent concurrent work needs branch or filesystem isolation. Keep useful command output when another contributor can reuse it. Commit and push authorized progress on the existing branch.

The primary workspace is the default for sequential work. A new branch, agent, review, or mission alone does not justify a separate worktree. For independent concurrent work that needs isolation, use a direct child of `.worktree/` in the primary workspace; confirm Git ignores it and that it remains visible and persistent. Keep durable data in the primary workspace and remove owned worktrees after successful integration and preservation.

Reuse an existing repository checkout when possible. A clone is a separately fetched repository copy; create one only for a concrete isolation need and keep it under `.workspace/` when that is the project's convention. A worktree shares the local repository metadata while providing a separate working tree for concurrent branch work. Caches, indexes, logs, and private inputs are local runtime state, not canonical repository copies; keep them in designated ignored state directories, never inside them as hidden clones.

Treat temporary checkouts, worktrees, execution homes, staging files, generated stores, tests, and simulation outputs as resources with a purpose and lifecycle. The same applies to shared `/tmp` and project-designated `.local/` and `.staging/` paths: location and persistence are not lifecycle states. Preserve useful results in their owners, then clean up owned temporary or obsolete artifacts when the work ends. Automate cleanup on success, failure, and interruption where practical; keep leftovers recoverable, and preserve user data, active work, and intentionally useful caches.

For every active mission, the coordinator checks `.alchemy/incoming/<mission-id>/` in the primary workspace after each meaningful step or review and before the next. At normal Git integration and push boundaries, safely integrate the configured upstream before checking for remote owner steers. Repository-safe steers can be tracked; commit their removal with any persistent mission change after local preservation. Confidential local inputs must not be staged. Keep the mission document as the current mission definition. Preserve original steers under `.local/steering/<mission-id>/originals/` and their processing records under `.local/steering/<mission-id>/processed/`.

[Full skill](../.claude/skills/alchemy-orchestrate/SKILL.md)


The optional Codex mission runner dispatches the Researcher / Engineer, then a Meditator after a normally completed turn while the mission remains active. It recovers the prior completed role from retained logs and supplies the immediately preceding session directory to meditation and explicit reviewer turns. Use `--role reviewer` at a meaningful publication checkpoint; the reviewer remains an independent quality assurance turn using the project's review/disposition mechanism. Shared persona prompts are in the [cognitive roles skill](../.agents/skills/cognitive-roles/SKILL.md).

The runner records each invocation under `.alchemy/logs/<mission-id>/`. It shows output live, stores stdout, stderr, and lifecycle events in unique JSONL segments, compresses closed segments, and expires the oldest closed material at the workspace limit. Defaults are 50 MiB per segment and 1 GiB total; `ALCHEMY_LOG_SEGMENT_BYTES` and `ALCHEMY_LOG_RETENTION_BYTES` change them. Keep `.alchemy/logs/` ignored because logs can contain sensitive prompts and tool output.
