#!/usr/bin/env python3
"""Run fresh Codex turns until the selected Alchemy mission becomes terminal."""

from __future__ import annotations

import argparse
import codecs
import datetime as dt
import fcntl
import gzip
import hashlib
import json
import os
import re
import selectors
import signal
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any


MISSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
TERMINAL_CODES = {"paused": 75, "complete": 0, "escalation": 76}
# The shell driver continues only after a successful, still-active step.
STEP_CONTINUE = 10
DEFAULT_SEGMENT_BYTES = 50 * 1024 * 1024
DEFAULT_RETENTION_BYTES = 1024 * 1024 * 1024
LOG_SEGMENT_PATTERN = re.compile(r"segment-[0-9]{4}\.log(?:\.gz)?\Z")
COGNITIVE_ROLES = {"researcher", "reviewer", "meditator"}


def configured_bytes(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a positive integer number of bytes") from exc
    if value < 1:
        raise ValueError(f"{name} must be a positive integer number of bytes")
    return value


class MissionLog:
    """Private, per-invocation JSONL capture with bounded closed-run retention."""

    def __init__(self, root: Path, mission_id: str, segment_bytes: int, retention_bytes: int):
        self.logs_root = root / ".alchemy" / "logs"
        self.mission_root = self.logs_root / mission_id
        self.segment_bytes = segment_bytes
        self.retention_bytes = retention_bytes
        self.segment_index = 0
        self.segment_size = 0
        self.segment = None
        self.segment_path: Path | None = None
        self.decoders: dict[str, Any] = {}
        self.disabled = False
        self.warned = False
        self._global_lock = self._open_lock(self.logs_root / ".retention.lock")
        self.run_id = f"{dt.datetime.now(dt.timezone.utc):%Y%m%dT%H%M%S.%fZ}-{os.getpid()}-{uuid.uuid4().hex[:8]}"
        self.run_dir = self.mission_root / f"codex-mission-{self.run_id}"
        try:
            self.run_dir.mkdir(parents=True, mode=0o700)
            self.marker = self.run_dir / ".alchemy-codex-run.json"
            self.marker.write_text(json.dumps({"mission": mission_id, "run_id": self.run_id}) + "\n", encoding="utf-8")
            self.marker.chmod(0o600)
            self.active_lock = self._open_lock(self.run_dir / ".active.lock")
        except BaseException:
            self._global_lock.close()
            raise
        fcntl.flock(self._global_lock.fileno(), fcntl.LOCK_UN)
        try:
            self._open_segment()
        except BaseException:
            fcntl.flock(self.active_lock.fileno(), fcntl.LOCK_UN)
            self.active_lock.close()
            self._global_lock.close()
            raise

    @staticmethod
    def _open_lock(path: Path):
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        stream = os.fdopen(descriptor, "a+b")
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        return stream

    def _open_segment(self) -> None:
        self.segment_index += 1
        path = self.run_dir / f"segment-{self.segment_index:04d}.log"
        self.segment = os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb")
        self.segment_path = path
        self.segment_size = 0
        self._prune()

    def _warn(self, exc: BaseException) -> None:
        if not self.warned:
            print(f"warning: Alchemy mission log unavailable or incomplete: {exc}", file=sys.stderr, flush=True)
            self.warned = True

    def _record(self, record: dict[str, Any]) -> None:
        if self.disabled or self.segment is None:
            return
        encoded = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8", errors="replace")
        try:
            if self.segment_size and self.segment_size + len(encoded) > self.segment_bytes:
                self._close_segment()
                self._open_segment()
            self.segment.write(encoded)
            self.segment.flush()
            self.segment_size += len(encoded)
        except OSError as exc:
            self.disabled = True
            self._warn(exc)

    def event(self, event: str, **fields: Any) -> None:
        self._record({"time": dt.datetime.now(dt.timezone.utc).isoformat(), "event": event, **fields})

    def output(self, stream: str, data: bytes) -> None:
        decoder = self.decoders.setdefault(stream, codecs.getincrementaldecoder("utf-8")("replace"))
        self._record({
            "time": dt.datetime.now(dt.timezone.utc).isoformat(),
            "stream": stream,
            "text": decoder.decode(data, final=False),
        })

    def _close_segment(self) -> None:
        if self.segment is None:
            return
        raw_path = self.segment_path
        if raw_path is None:
            self.segment.close()
            self.segment = None
            return
        try:
            self.segment.flush()
            self.segment.close()
            compressed_path = raw_path.with_suffix(raw_path.suffix + ".gz")
            with raw_path.open("rb") as source, gzip.open(compressed_path, "wb", compresslevel=6) as target:
                shutil.copyfileobj(source, target)
            compressed_path.chmod(0o600)
            raw_path.unlink()
        except OSError as exc:
            self._warn(exc)
        finally:
            self.segment = None
            self.segment_path = None

    def _prune(self) -> None:
        try:
            lock_path = self.logs_root / ".retention.lock"
            lock_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
            with os.fdopen(descriptor, "a+b") as lock:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                candidates: list[tuple[float, Path, Path | None, int]] = []
                managed_paths: set[Path] = set()
                managed_total = 0
                for marker in self.logs_root.rglob(".alchemy-codex-run.json"):
                    run_dir = marker.parent
                    active = False
                    try:
                        active_fd = os.open(run_dir / ".active.lock", os.O_CREAT | os.O_RDWR, 0o600)
                        with os.fdopen(active_fd, "a+b") as active_handle:
                            try:
                                fcntl.flock(active_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                            except BlockingIOError:
                                active = True
                        files = [path for path in run_dir.iterdir() if LOG_SEGMENT_PATTERN.fullmatch(path.name)]
                        run_size = sum(path.stat().st_size for path in files)
                        managed_total += run_size
                        managed_paths.update(files)
                        if active:
                            # The writer holds its run lock; only compressed segments
                            # are closed and immutable while that lock is held.
                            for path in files:
                                if path.name.endswith(".log.gz"):
                                    size = path.stat().st_size
                                    candidates.append((path.stat().st_mtime, run_dir, path, size))
                        elif files:
                            candidates.append((min(path.stat().st_mtime for path in files), run_dir, None, run_size))
                    except OSError:
                        continue
                unmanaged_total = 0
                for path in self.logs_root.rglob("*"):
                    if not path.is_file() or path in managed_paths or path.name in {
                        ".active.lock", ".alchemy-codex-run.json", ".retention.lock"
                    }:
                        continue
                    try:
                        unmanaged_total += path.stat().st_size
                    except OSError:
                        continue
                retained_total = managed_total + unmanaged_total
                for _, run_dir, closed_segment, size in sorted(candidates):
                    if retained_total <= self.retention_bytes:
                        break
                    try:
                        if closed_segment is not None:
                            closed_segment.unlink()
                        else:
                            # Recheck the run lock before removing an inactive run
                            # in case a new process opened it after enumeration.
                            active_fd = os.open(run_dir / ".active.lock", os.O_CREAT | os.O_RDWR, 0o600)
                            with os.fdopen(active_fd, "a+b") as active_handle:
                                try:
                                    fcntl.flock(active_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                                except BlockingIOError:
                                    continue
                                shutil.rmtree(run_dir)
                        retained_total -= size
                    except OSError as exc:
                        self._warn(exc)
                if retained_total > self.retention_bytes:
                    self._warn(OSError(
                        f"retention limit is {self.retention_bytes} bytes; active or unowned data prevents pruning "
                        f"({retained_total} bytes retained, including {unmanaged_total} unowned bytes)"
                    ))
        except OSError as exc:
            self._warn(exc)

    def close(self) -> None:
        for stream, decoder in self.decoders.items():
            trailing = decoder.decode(b"", final=True)
            if trailing:
                self._record({
                    "time": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "stream": stream,
                    "text": trailing,
                })
        self._close_segment()
        try:
            fcntl.flock(self._global_lock.fileno(), fcntl.LOCK_EX)
            fcntl.flock(self.active_lock.fileno(), fcntl.LOCK_UN)
            self._global_lock.close()
            self.active_lock.close()
            self._prune()
        except OSError as exc:
            self._warn(exc)


def mission_status(path: Path) -> str:
    matches = [
        line.partition(":")[2].strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip().lower().startswith("status:")
    ]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one Status line in {path}")
    value = re.sub(r"[*_`]+", "", matches[0]).strip()
    if value == "Active":
        return "active"
    normalized = value.casefold()
    if normalized.startswith("paused") or normalized.startswith("pause"):
        return "paused"
    if normalized.startswith("complete") or normalized.startswith("completed"):
        return "complete"
    if normalized.startswith("escalat") or normalized.startswith("blocked"):
        return "escalation"
    raise ValueError(f"unrecognized mission status {matches[0]!r} in {path}")


def previous_session(root: Path, mission_id: str) -> tuple[str | None, int | None, Path | None]:
    """Return the last completed role, turn, and retained run directory, if any."""
    mission_root = root / ".alchemy" / "logs" / mission_id
    latest: tuple[float, str, int, Path] | None = None
    if not mission_root.is_dir():
        return None, None, None
    for path in mission_root.rglob("segment-*.log*"):
        if not LOG_SEGMENT_PATTERN.fullmatch(path.name):
            continue
        try:
            timestamp = path.stat().st_mtime
            opener = gzip.open if path.name.endswith(".gz") else open
            with opener(path, "rt", encoding="utf-8", errors="replace") as stream:
                for line in stream:
                    try:
                        record = json.loads(line)
                    except (json.JSONDecodeError, TypeError):
                        continue
                    role = record.get("role") if record.get("event") == "role_completed" else None
                    turn = record.get("turn")
                    if role in COGNITIVE_ROLES and isinstance(turn, int):
                        try:
                            event_time = dt.datetime.fromisoformat(record["time"]).timestamp()
                        except (KeyError, TypeError, ValueError):
                            event_time = timestamp
                        if latest is None or event_time >= latest[0]:
                            latest = (event_time, role, turn, path.parent)
        except OSError:
            continue
    return (latest[1], latest[2], latest[3]) if latest else (None, None, None)


def next_role(previous: str | None) -> str:
    if previous == "researcher":
        return "meditator"
    return "researcher"


def turn_prompt(
    mission_id: str,
    role: str,
    prior_role: str | None,
    prior_turn: int | None,
    prior_session: Path | None,
) -> str:
    previous = ""
    if prior_session is not None and prior_turn is not None and role == "reviewer":
        previous = (
            f"The immediately preceding completed session was turn {prior_turn} ({prior_role}) "
            f"in `{prior_session}`. Read its segment files in numeric order; they may be rotated "
            "or compressed. Locate that turn's `role_dispatched` and `role_completed` events and "
            "inspect the stdout/stderr records between those boundaries.\n\n"
        )
    elif prior_session is not None and prior_turn is not None and role == "meditator":
        previous = (
            f"The immediately preceding completed session was turn {prior_turn} ({prior_role}) "
            f"in `{prior_session}`. Its segment files may be rotated or compressed. You may "
            "explore this history if curiosity leads there, alongside the mission's broader "
            "history, knowledge, tools, and skills. It does not have to be the focus of "
            "meditation.\n\n"
        )
    if role == "developer":
        return f"""Continue the maintenance mission {mission_id} as its Developer-Trainer.

Read the tracked mission, owner instructions and incoming steers. You are the
external experimenter, not a subject of the ordinary cognitive role cycle.
Choose the next useful development or behavioral experiment from the evidence.
Invoke individual subject sessions when useful, observe their actual behavior,
and integrate justified improvements. Do not start a competing autonomous
loop on this maintenance mission or assume a scientific subject's assignment.
Keep the mission status and durable continuity current; respect its authority,
review, verification and steering boundaries. This invocation is one fresh
Developer-Trainer session."""
    if role == "meditator":
        purpose = """First read the mission, its owner instructions, and its inbox to understand
the current authority, constraints, and available history. Apply the Alchemy
lifecycle and steering instructions: resolve clear owner steers that affect
this mission, and stop for ambiguous steers that need owner routing. Then let
the Meditator persona and your own curiosity guide what, if anything, you
explore. You do not have an assigned mission task or required deliverable.
If worthwhile learning merits a durable change, integrate it into its existing
canonical owner and preserve unrelated work. An honest meditation may end
without a change or report."""
    elif role == "reviewer":
        purpose = """First read the mission, its owner instructions, and its inbox. Apply the
Alchemy lifecycle and steering instructions. Resolve clear owner steers before
other work; stop for ambiguous steers that need owner routing. Independently
review the current coherent work or evidence at this publication checkpoint.
Inspect the actual changes and the reasoning, evidence, and verification that
support them; assess fit with the owner's purpose and report material findings
through the existing review/disposition mechanism. Keep the review independent
and proportionate. Do not take over implementation or continue the next mission
step. If there is no reviewable result, say so and stop without inventing one."""
    else:
        purpose = """First read the mission, its owner instructions, and its inbox. Apply the
Alchemy lifecycle and steering instructions. Resolve clear owner steers before
other work; stop for ambiguous steers that need owner routing. Perform the next
useful coherent mission step, integrate its result into the existing canonical
owners, and preserve unrelated work."""
    return f"""Continue Alchemy mission `{mission_id}` in this fresh Codex context.

Your cognitive role for this turn is **{role}**. Read the matching persona in
`.agents/skills/cognitive-roles/SKILL.md` and let that purpose shape your work.
{previous}
{purpose}

This invocation is one turn; leave durable continuity in the existing mission
and knowledge owners, not in new runtime state.

Keep the mission's single `Status:` line current: use `Active` while work
remains, `Paused` when the owner has paused it, `Complete` when its objective is
complete, and `Escalation required: <specific question>` when owner authority
or input is needed. Stop work after setting a terminal status. Do not change
the status of any other mission."""


class StopRequest:
    value: str | None = None
    process: subprocess.Popen[bytes] | None = None
    log: MissionLog | None = None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--mission-id", required=True)
    parser.add_argument("--enable", action="append", default=[])
    parser.add_argument("--role", choices=("auto", *sorted(COGNITIVE_ROLES)), default="auto",
                        help="dispatch a specific first role, or continue the retained learning cycle")
    parser.add_argument("--step", action="store_true",
                        help="run at most one session; exit 10 only to continue an active mission")
    parser.add_argument("--developer", action="store_true",
                        help="with --step, dispatch the external Developer-Trainer instead of a cognitive role")
    args = parser.parse_args()
    if args.developer and (not args.step or args.role != "auto"):
        parser.error("--developer requires --step and cannot be combined with an explicit role")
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
    previous_role, prior_turn, prior_session = (
        (None, None, None) if args.developer else previous_session(root, args.mission_id)
    )
    role = "developer" if args.developer else (args.role if args.role != "auto" else next_role(previous_role))
    mission_log: MissionLog | None = None
    try:
        mission_log = MissionLog(
            root,
            args.mission_id,
            configured_bytes("ALCHEMY_LOG_SEGMENT_BYTES", DEFAULT_SEGMENT_BYTES),
            configured_bytes("ALCHEMY_LOG_RETENTION_BYTES", DEFAULT_RETENTION_BYTES),
        )
        mission_log.event("mission_loop_started", mission=args.mission_id, pid=os.getpid())
    except (OSError, ValueError) as exc:
        print(f"warning: Alchemy mission logging disabled: {exc}", file=sys.stderr, flush=True)
    request.log = mission_log
    if args.step and mission_log is None:
        return finish("failed", 2, 0, "step mode requires retained session logging")

    def handle_signal(signum: int, _frame: Any) -> None:
        request.value = "pause" if hasattr(signal, "SIGUSR1") and signum == signal.SIGUSR1 else "stop"
        if request.log is not None:
            request.log.event("signal_received", signal=signum, action=request.value)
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
            return finish("failed", 2, turns, str(exc), mission_log)
        if status != "active":
            return finish(status, TERMINAL_CODES[status], turns, log=mission_log)

        command = [sys.executable, str(runner), "--root", str(root)]
        for feature in args.enable:
            command.extend(("--enable", feature))
        prompt = turn_prompt(args.mission_id, role, previous_role, prior_turn, prior_session)
        prompt_sha256 = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        command.extend(("--", prompt))
        turns += 1
        turn_event = {"event": "alchemy_mission_turn_started", "mission": args.mission_id, "turn": turns}
        print(json.dumps(turn_event), file=sys.stderr, flush=True)
        if mission_log is not None:
            mission_log.event(**turn_event)
            mission_log.event(
                "role_dispatched",
                mission=args.mission_id,
                turn=turns,
                role=role,
                prompt_sha256=prompt_sha256,
            )
        try:
            child = subprocess.Popen(
                command,
                cwd=root,
                start_new_session=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=0,
            )
        except OSError as exc:
            return finish("failed", 2, turns, str(exc), mission_log)
        request.process = child
        child_code = relay_child_output(child, mission_log)
        request.process = None

        if request.value == "pause":
            return finish("paused", 75, turns, log=mission_log)
        if request.value == "stop":
            return finish("stopped", 143, turns, log=mission_log)
        if child_code != 0:
            if child_code == 75:
                return finish("paused", child_code, turns, log=mission_log)
            if child_code == 143:
                return finish("stopped", child_code, turns, log=mission_log)
            # Do not let a child failure masquerade as the shell continuation code.
            if args.step and child_code == STEP_CONTINUE:
                return finish("failed", 1, turns, "child exited with reserved step code 10", mission_log)
            return finish("failed", child_code, turns, log=mission_log)
        if mission_log is not None:
            mission_log.event("role_completed", mission=args.mission_id, turn=turns, role=role)
        if args.step:
            if mission_log is None or mission_log.disabled:
                return finish("failed", 2, turns, "step logging incomplete", mission_log)
            try:
                status = mission_status(mission)
            except (OSError, ValueError) as exc:
                return finish("failed", 2, turns, str(exc), mission_log)
            if status != "active":
                return finish(status, TERMINAL_CODES[status], turns, log=mission_log)
            return finish("active", STEP_CONTINUE, turns, log=mission_log)
        previous_role, prior_turn = role, turns
        prior_session = mission_log.run_dir if mission_log is not None else prior_session
        role = next_role(role)


def relay_child_output(child: subprocess.Popen[bytes], log: MissionLog | None) -> int:
    """Stream child stdout and stderr independently while recording both."""
    if child.stdout is None or child.stderr is None:
        raise RuntimeError("child output pipes were not created")
    selector = selectors.DefaultSelector()
    streams = ((child.stdout, "stdout", sys.stdout), (child.stderr, "stderr", sys.stderr))
    for pipe, name, destination in streams:
        selector.register(pipe, selectors.EVENT_READ, (name, destination))
    try:
        while selector.get_map():
            for key, _ in selector.select():
                pipe = key.fileobj
                name, destination = key.data
                try:
                    chunk = os.read(pipe.fileno(), 8192)
                except OSError as exc:
                    if log is not None:
                        log.event("output_read_failed", stream=name, error=str(exc))
                    selector.unregister(pipe)
                    pipe.close()
                    continue
                if not chunk:
                    selector.unregister(pipe)
                    pipe.close()
                    continue
                try:
                    binary = getattr(destination, "buffer", None)
                    if binary is not None:
                        binary.write(chunk)
                        binary.flush()
                    else:
                        destination.write(chunk.decode("utf-8", errors="replace"))
                        destination.flush()
                except (OSError, BrokenPipeError) as exc:
                    if log is not None:
                        log.event("terminal_write_failed", stream=name, error=str(exc))
                if log is not None:
                    log.output(name, chunk)
    finally:
        selector.close()
    return child.wait()


def finish(status: str, code: int, turns: int, detail: str | None = None, log: MissionLog | None = None) -> int:
    result: dict[str, Any] = {
        "event": "alchemy_mission_loop_finished",
        "status": status,
        "turns": turns,
        "exit_code": code,
    }
    if detail:
        result["detail"] = detail
    if log is not None:
        log.event("mission_loop_finished", **{key: value for key, value in result.items() if key != "event"})
        log.close()
    print(json.dumps(result, separators=(",", ":")), file=sys.stderr, flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
