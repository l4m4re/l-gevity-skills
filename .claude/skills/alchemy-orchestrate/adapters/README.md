# Runtime adapters

The adapters install optional reviewer and implementer definitions for Claude Code and Codex. The lead chooses when to use them; neither runtime is configured with agent-count or turn limits.

Install from a project root:

```text
python <skills>/alchemy-orchestrate/scripts/init_workspace.py --runtime claude-code|codex|all
```

For a bounded, disposable Codex turn, see
[`scripts/codex_disposable.py`](../scripts/codex_disposable.py). It keeps the
mission in the project and removes the temporary CLI session after the turn.
It does not replace the coordinator or the native Goal runtime for sustained
work.

The installer keeps existing files. When a target already contains different content, it writes a .l-gevity copy for review instead of overwriting it. It also creates an ignored .alchemy/runs directory for optional command evidence.

Use --uninstall to remove only files that still match the installed version. Edited files and non-empty run directories remain.

Claude Code settings continue to ask before pull-request creation and destructive cleanup, and deny force-push and destructive Git commands. Ordinary pushes to the active branch are available when the task authorizes them. Codex agents inherit the parent session's sandbox and approval settings.
