# Runtime adapters

The adapters install optional reviewer and implementer definitions for Claude Code and Codex. The lead chooses when to use them; neither runtime is configured with agent-count or turn limits.

Install from a project root:

```text
python <skills>/alchemy-orchestrate/scripts/init_workspace.py --runtime claude-code|codex|all
```

For a bounded disposable Codex turn, see
[`scripts/codex_disposable.py`](../scripts/codex_disposable.py). For explicit
successive fresh turns, use
[`scripts/codex_mission.py`](../scripts/codex_mission.py) with an existing
mission document whose `Status:` is `Active`. It rechecks that mission document
between turns and stops on pause, completion, escalation, or execution failure;
the mission document remains the only durable status. Native Goal execution
remains available as another runtime.

The installer keeps existing files. When a target already contains different content, it writes a .l-gevity copy for review instead of overwriting it. It also creates an ignored .alchemy/runs directory for optional command evidence.

Use --uninstall to remove only files that still match the installed version. Edited files and non-empty run directories remain.

Claude Code settings continue to ask before pull-request creation and destructive cleanup, and deny force-push and destructive Git commands. Ordinary pushes to the active branch are available when the task authorizes them. Codex agents inherit the parent session's sandbox and approval settings.
