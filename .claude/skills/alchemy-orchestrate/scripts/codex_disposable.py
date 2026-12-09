#!/usr/bin/env python3
"""Run one Codex CLI turn with isolated, temporary session state."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any


class StopRequest:
    value: str | None = None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--enable", action="append", default=[])
    parser.add_argument("prompt", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    prompt_parts = args.prompt[1:] if args.prompt[:1] == ["--"] else args.prompt
    prompt = " ".join(prompt_parts).strip()
    if not prompt:
        parser.error("provide a prompt after --")
    if not args.root.is_dir():
        parser.error(f"not a directory: {args.root}")
    if os.name != "posix":
        parser.error("this optional helper requires POSIX process and signal behavior")

    source_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()
    if not (source_home / "auth.json").is_file():
        parser.error(f"no auth.json in CODEX_HOME={source_home}")
    if shutil.which("codex") is None:
        parser.error("codex CLI is not on PATH")

    request = StopRequest()
    signal.signal(signal.SIGINT, lambda *_: setattr(request, "value", "stop"))
    signal.signal(signal.SIGTERM, lambda *_: setattr(request, "value", "stop"))
    if hasattr(signal, "SIGUSR1"):
        signal.signal(signal.SIGUSR1, lambda *_: setattr(request, "value", "pause"))

    usage: dict[str, int] = {}
    started = time.monotonic()
    child_status = 1
    with tempfile.TemporaryDirectory(prefix="alchemy-codex-", dir=source_home) as temp_home:
        isolated_home = Path(temp_home)
        for filename in ("auth.json", "config.toml"):
            source = source_home / filename
            if source.exists():
                (isolated_home / filename).symlink_to(source)

        command = ["codex", "exec", "--json", "--color", "never", "-C", str(args.root.resolve())]
        for feature in args.enable:
            command.extend(("--enable", feature))
        command.append(prompt)
        env = dict(os.environ, CODEX_HOME=str(isolated_home))
        process = subprocess.Popen(
            command,
            cwd=args.root,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=sys.stderr,
            text=True,
            bufsize=1,
            start_new_session=True,
        )
        try:
            if process.stdout is None:
                raise RuntimeError("could not read Codex JSONL output")
            for line in process.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()
                try:
                    event: dict[str, Any] = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("type") == "turn.completed":
                    usage = event.get("usage", {})
            child_status = process.wait()
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            raise

    summary = {
        "event": "codex_turn_finished",
        "exit_code": child_status,
        "request": request.value,
        "elapsed_seconds": round(time.monotonic() - started, 2),
        "usage": usage,
        "session_files_retained": False,
    }
    print(json.dumps(summary, separators=(",", ":")), file=sys.stderr, flush=True)
    if child_status != 0:
        return child_status
    if request.value == "pause":
        return 75
    if request.value == "stop":
        return 143
    return child_status


if __name__ == "__main__":
    raise SystemExit(main())
