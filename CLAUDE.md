# Contributor guidance

Use the smallest useful part of Alchemy. Routine work needs no staged process; structural work should answer only the design questions that can change the outcome.

Read the target code and its callers before extending it. Follow the repository's working conventions, preserve user changes, and keep edits tied to the requested result.

Use the primary workspace for sequential work. Create another worktree only when independent concurrent work needs isolation, and place it at `.worktree/<meaningful-name>` under the primary workspace. Ensure this directory is Git-ignored, visible from the primary VS Code workspace, and on persistent host-backed storage in a devcontainer. Do not nest worktree directories. Keep persistent private project data under the primary workspace's `.local/`; keep recoverable intermediate results under `.staging/`; reserve `/tmp` for immediately disposable files. Use `$HOME` for global tool configuration, authentication, or required infrastructure.

Delegate when work is independent or a separate review adds value. Give agents a clear objective and file ownership where edits could overlap. Review important changes by reading the actual diff and reasoning.

For each active mission, the coordinator checks `.alchemy/incoming/<mission-id>/` in the primary workspace after each meaningful step, work package, hand-off, or review and before starting the next step. Integrate clear steers into the current mission definition and execution plan; preserve originals and processing provenance outside the mission document. Check once more before declaring completion. The coordinator remains responsible for these checks and mission updates.

Use existing tests and checks that cover the change. Do not create tests or reports solely to satisfy process. State plainly what ran and what did not.

Use Git to preserve progress and history. Commit coherent work and push to the active branch when the task authorizes it. Never force-push or discard unrelated work.
