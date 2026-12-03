#!/usr/bin/env python3
"""Optionally run commands and save their output for another contributor to review."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except OSError:
        return None
    if result.returncode:
        return None
    return result.stdout.decode("utf-8", "replace").strip()


def workspace_state(root: Path) -> dict[str, Any]:
    head = git(root, "rev-parse", "HEAD")
    changes = git(root, "status", "--porcelain", "--untracked-files=all") or ""
    return {
        "head": head,
        "worktree": "modified" if changes else "clean",
        "changes_sha256": hashlib.sha256(changes.encode("utf-8")).hexdigest(),
    }


def run(commands: list[str], root: Path, out: Path, reuse_identical: bool) -> dict[str, Any]:
    before = workspace_state(root)
    out.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    reused: dict[str, dict[str, Any]] = {}

    for index, command in enumerate(commands, start=1):
        command_hash = hashlib.sha256(command.encode("utf-8")).hexdigest()[:16]
        stem = f"{index:02d}-{command_hash}"
        log_path = out / f"{stem}.log"
        previous = reused.get(command) if reuse_identical else None
        if previous:
            output = (out / previous["log"]).read_bytes()
            exit_code = previous["exit_code"]
        else:
            try:
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=root,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    check=False,
                )
                output, exit_code = result.stdout, result.returncode
            except OSError as exc:
                output, exit_code = str(exc).encode("utf-8", "replace"), 127
        log_path.write_bytes(output)
        record: dict[str, Any] = {
            "command": command,
            "exit_code": exit_code,
            "head": before["head"],
            "worktree_before": before["worktree"],
            "changes_before_sha256": before["changes_sha256"],
            "log": log_path.name,
            "log_sha256": hashlib.sha256(output).hexdigest(),
        }
        if previous:
            record["reused_from"] = previous["log"]
        (out / f"{stem}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        records.append(record)
        reused.setdefault(command, record)

    after = workspace_state(root)
    return {
        "before": before,
        "after": after,
        "commands": records,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository or workspace root")
    parser.add_argument("--out", type=Path, help="directory for command logs; defaults to .alchemy/runs/evidence")
    parser.add_argument("--command", action="append", required=True, help="command to run; may be repeated")
    parser.add_argument("--reuse-identical", action="store_true", help="reuse identical commands in this invocation")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"{args.root}: --root is not a directory")
    out = args.out.resolve() if args.out else root / ".alchemy" / "runs" / "evidence"
    result = run(args.command, root, out, args.reuse_identical)
    print(json.dumps(result, indent=2))
    return 0 if all(item["exit_code"] == 0 for item in result["commands"]) else 1


if __name__ == "__main__":
    sys.exit(main())
