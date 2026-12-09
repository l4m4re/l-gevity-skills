#!/usr/bin/env python3
"""Run fresh Codex turns until the selected Alchemy mission becomes terminal."""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
from pathlib import Path
from typing import Any


MISSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
TERMINAL_CODES = {"paused": 75, "complete": 0, "escalation": 76}


def mission_status(path: Path) -> str:
    matches = [
        line.partition(":")[2].strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip().lower().startswith("status:")
    ]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one Status line in {path}")
    value = re.sub(r"[*_`]+", "", matches[0]).strip().lower()
    if value.startswith("active"):
        return "active"
    if value.startswith("paused") or value.startswith("pause"):
        return "paused"
    if value.startswith("complete") or value.startswith("completed"):
        return "complete"
    if value.startswith("escalat") or value.startswith("blocked"):
        return "escalation"
    raise ValueError(f"unrecognized mission status {matches[0]!r} in {path}")


def turn_prompt(mission_id: str) -> str:
    return f"""Continue Alchemy mission `{mission_id}` in this fresh Codex context.

First read `.alchemy/missions/{mission_id}.md`, its owner instructions, and
`.alchemy/incoming/{mission_id}/`. Apply the Alchemy lifecycle and steering
instructions. Resolve clear owner steers before other work; stop for ambiguous
steers that need owner routing. Perform the next useful coherent mission step,
integrate its result into the existing canonical owners, and preserve unrelated
work. This invocation is one turn; leave durable continuity in the existing
mission and knowledge owners, not in new runtime state.

Keep the mission's single `Status:` line current: use `Active` while work
remains, `Paused` when the owner has paused it, `Complete` when its objective is
complete, and `Escalation required: <specific question>` when owner authority
or input is needed. Stop work after setting a terminal status. Do not change
the status of any other mission. In particular, keep the STPT FGC mission
paused unless its owner explicitly restarts it."""


class StopRequest:
    value: str | None = None
    process: subprocess.Popen[bytes] | None = None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--mission-id", required=True)
    parser.add_argument("--enable", action="append", default=[])
    args = parser.parse_args()
    if not MISSION_ID.fullmatch(args.mission_id):
        parser.error("mission ID must be a simple filename-safe identifier")
    root = args.root.resolve()
    mission = root / ".alchemy" / "missions" / f"{args.mission_id}.md"
    if not mission.is_file():
        parser.error(f"mission does not exist: {mission}")
    runner = Path(__file__).with_name("codex_disposable.py")
    if not runner.is_file():
        parser.error(f"disposable turn runner does not exist: {runner}")
    if os.name != "posix":
        parser.error("this optional helper requires POSIX process and signal behavior")

    request = StopRequest()

    def handle_signal(signum: int, _frame: Any) -> None:
        request.value = "pause" if hasattr(signal, "SIGUSR1") and signum == signal.SIGUSR1 else "stop"
        child = request.process
        if child is not None and child.poll() is None:
            try:
                child.send_signal(signum)
            except ProcessLookupError:
                pass

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, handle_signal)
    if hasattr(signal, "SIGUSR1"):
        signal.signal(signal.SIGUSR1, handle_signal)

    turns = 0
    while True:
        try:
            status = mission_status(mission)
        except (OSError, ValueError) as exc:
            return finish("failed", 2, turns, str(exc))
        if status != "active":
            return finish(status, TERMINAL_CODES[status], turns)

        command = [sys.executable, str(runner), "--root", str(root)]
        for feature in args.enable:
            command.extend(("--enable", feature))
        command.extend(("--", turn_prompt(args.mission_id)))
        turns += 1
        print(json.dumps({"event": "alchemy_mission_turn_started", "mission": args.mission_id, "turn": turns}), file=sys.stderr, flush=True)
        try:
            child = subprocess.Popen(command, cwd=root, start_new_session=True)
        except OSError as exc:
            return finish("failed", 2, turns, str(exc))
        request.process = child
        child_code = child.wait()
        request.process = None

        if request.value == "pause":
            return finish("paused", 75, turns)
        if request.value == "stop":
            return finish("stopped", 143, turns)
        if child_code != 0:
            if child_code == 75:
                return finish("paused", child_code, turns)
            if child_code == 143:
                return finish("stopped", child_code, turns)
            return finish("failed", child_code, turns)


def finish(status: str, code: int, turns: int, detail: str | None = None) -> int:
    result: dict[str, Any] = {
        "event": "alchemy_mission_loop_finished",
        "status": status,
        "turns": turns,
        "exit_code": code,
    }
    if detail:
        result["detail"] = detail
    print(json.dumps(result, separators=(",", ":")), file=sys.stderr, flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
