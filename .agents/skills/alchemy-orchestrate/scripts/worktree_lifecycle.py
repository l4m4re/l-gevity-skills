#!/usr/bin/env python3
"""Track Alchemy-owned Git worktrees and remove only integrated, clean ones."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


RUN_SCHEMA = "alchemy-worktree-run/1"
WORKTREE_SCHEMA = "alchemy-worktree/1"
PACKAGE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")
COMMIT_RE = re.compile(r"^[0-9a-fA-F]{7,64}$")
RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


class LifecycleError(Exception):
    """A fail-closed lifecycle input or Git-state error."""


def _git(root: Path, args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if check and result.returncode:
        detail = result.stderr.strip().splitlines()
        message = detail[-1] if detail else "Git command failed"
        raise LifecycleError(message)
    return result


def _repo_root(value: str) -> Path:
    candidate = Path(value).resolve()
    result = _git(candidate, ["rev-parse", "--show-toplevel"])
    return Path(result.stdout.strip()).resolve()


def _common_dir(root: Path) -> Path:
    value = _git(root, ["rev-parse", "--git-common-dir"]).stdout.strip()
    common = Path(value)
    if not common.is_absolute():
        common = root / common
    return common.resolve()


def _run_dir(root: Path, value: str) -> Path:
    candidate = Path(value)
    if not candidate.is_absolute():
        candidate = root / candidate
    if candidate.is_symlink():
        raise LifecycleError("run directory cannot be a symbolic link")
    candidate = candidate.resolve()
    if candidate == root or not candidate.is_relative_to(root):
        raise LifecycleError("run directory must resolve inside the repository")
    return candidate


def _ensure_ignored(root: Path, run_dir: Path) -> None:
    probe = (run_dir / "worktrees" / ".alchemy-worktree-state-probe").relative_to(root)
    result = _git(root, ["check-ignore", "--quiet", "--no-index", "--", str(probe)], check=False)
    if result.returncode != 0:
        raise LifecycleError("run directory is not Git-ignored; initialize the Alchemy state directory first")


def _worktree_entries(root: Path) -> list[dict[str, str | None]]:
    result = subprocess.run(
        ["git", "-C", str(root), "worktree", "list", "--porcelain", "-z"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        detail = os.fsdecode(result.stderr).strip().splitlines()
        raise LifecycleError(detail[-1] if detail else "git worktree list failed")

    entries: list[dict[str, str | None]] = []
    current: dict[str, str | None] = {}
    for raw in result.stdout.split(b"\0"):
        if not raw:
            if current:
                if not current.get("path"):
                    raise LifecycleError("Git returned a worktree record without a path")
                entries.append(current)
                current = {}
            continue
        key, separator, value = raw.partition(b" ")
        if not separator:
            continue
        name = os.fsdecode(key)
        decoded = os.fsdecode(value)
        if name == "worktree":
            current["path"] = str(Path(decoded).resolve())
        elif name in {"branch", "HEAD"}:
            current["branch" if name == "branch" else "head"] = decoded
    if current:
        if not current.get("path"):
            raise LifecycleError("Git returned a worktree record without a path")
        entries.append(current)
    return entries


def _timestamp() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise LifecycleError(f"state file is missing or unsafe: {path.name}")
    if path.stat().st_size > 1_000_000:
        raise LifecycleError(f"state file is too large: {path.name}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise LifecycleError(f"cannot read valid JSON state from {path.name}") from exc
    if not isinstance(value, dict):
        raise LifecycleError(f"state file must contain an object: {path.name}")
    return value


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise LifecycleError(f"refusing symbolic-link state file: {path.name}")
    payload = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as temp:
            temp_name = temp.name
            temp.write(payload)
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp_name, path)
    except OSError as exc:
        raise LifecycleError(f"cannot update state file {path.name}") from exc
    finally:
        if temp_name and os.path.exists(temp_name):
            try:
                os.unlink(temp_name)
            except OSError:
                pass


def _run_state_path(run_dir: Path) -> Path:
    return run_dir / "worktrees.json"


def _load_run(root: Path, run_dir: Path) -> dict[str, Any]:
    _ensure_ignored(root, run_dir)
    state = _read_json(_run_state_path(run_dir))
    if state.get("schema") != RUN_SCHEMA:
        raise LifecycleError("unsupported or missing Alchemy worktree run schema")
    if state.get("run_id") != run_dir.name:
        raise LifecycleError("run directory does not match its recorded run ID")
    if state.get("repository") != str(_common_dir(root)):
        raise LifecycleError("run state belongs to a different Git repository")
    if not isinstance(state.get("baseline_paths"), list) or not all(
        isinstance(path, str) for path in state["baseline_paths"]
    ):
        raise LifecycleError("run state has invalid baseline worktree paths")
    if "cleanup_authorized" in state and not isinstance(state["cleanup_authorized"], bool):
        raise LifecycleError("run state has invalid cleanup authorization")
    # Older run-state records fail closed: cleanup must be explicitly opted in.
    state.setdefault("cleanup_authorized", False)
    return state


def _record_dir(run_dir: Path) -> Path:
    return run_dir / "worktrees"


def _record_path(run_dir: Path, package: str, attempt: int) -> Path:
    if not PACKAGE_RE.fullmatch(package):
        raise LifecycleError("package ID must contain only letters, digits, dot, underscore, or hyphen")
    if attempt < 1:
        raise LifecycleError("attempt must be a positive integer")
    return _record_dir(run_dir) / f"{package}-{attempt}.json"


def _load_records(run_dir: Path) -> list[dict[str, Any]]:
    directory = _record_dir(run_dir)
    if directory.is_symlink():
        raise LifecycleError("worktree state directory cannot be a symbolic link")
    if not directory.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        record = _read_json(path)
        if record.get("schema") != WORKTREE_SCHEMA:
            raise LifecycleError(f"unsupported or missing worktree schema in {path.name}")
        if record.get("run_id") != run_dir.name:
            raise LifecycleError(f"worktree record belongs to another run: {path.name}")
        if (
            not isinstance(record.get("package"), str)
            or not PACKAGE_RE.fullmatch(record["package"])
            or not isinstance(record.get("attempt"), int)
            or isinstance(record.get("attempt"), bool)
            or record["attempt"] < 1
            or record.get("origin") not in {"runtime", "agent-git"}
            or not isinstance(record.get("path"), str)
            or record.get("state") not in {
            "registered", "retained", "cleanup_pending", "removed", "absent", "missing"
            }
        ):
            raise LifecycleError(f"invalid worktree record: {path.name}")
        records.append(record)
    return records


def begin(root: Path, run_dir: Path, authorize_cleanup: bool = False) -> dict[str, Any]:
    if not RUN_ID_RE.fullmatch(run_dir.name):
        raise LifecycleError("run ID must contain only letters, digits, dot, underscore, or hyphen")
    _ensure_ignored(root, run_dir)
    state_path = _run_state_path(run_dir)
    if state_path.exists():
        state = _load_run(root, run_dir)
        _load_records(run_dir)
        if authorize_cleanup and not state["cleanup_authorized"]:
            state["cleanup_authorized"] = True
            state["cleanup_authorized_at"] = _timestamp()
            _write_json(state_path, state)
        return {
            "state": "already_started",
            "run_id": state["run_id"],
            "baseline_count": len(state["baseline_paths"]),
            "cleanup_authorized": state["cleanup_authorized"],
        }

    entries = _worktree_entries(root)
    state = {
        "schema": RUN_SCHEMA,
        "run_id": run_dir.name,
        "repository": str(_common_dir(root)),
        "base_commit": _git(root, ["rev-parse", "HEAD"]).stdout.strip(),
        "started_at": _timestamp(),
        "baseline_paths": sorted({str(entry["path"]) for entry in entries if entry.get("path")}),
        "cleanup_authorized": authorize_cleanup,
        "cleanup_authorized_at": _timestamp() if authorize_cleanup else None,
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    _write_json(state_path, state)
    return {
        "state": "started",
        "run_id": state["run_id"],
        "baseline_count": len(state["baseline_paths"]),
        "cleanup_authorized": state["cleanup_authorized"],
    }


def _absolute_worktree_path(root: Path, value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = root / path
    return path.resolve()


def register(
    root: Path,
    run_dir: Path,
    package: str,
    attempt: int,
    value: str,
    origin: str,
    expected_head: str | None,
) -> dict[str, Any]:
    run = _load_run(root, run_dir)
    record_path = _record_path(run_dir, package, attempt)
    requested_path = _absolute_worktree_path(root, value)
    if str(requested_path) in set(run["baseline_paths"]):
        raise LifecycleError("refusing to register a worktree that existed before this run")
    if expected_head is not None and not COMMIT_RE.fullmatch(expected_head):
        raise LifecycleError("expected head must be a hexadecimal commit ID")
    if origin not in {"runtime", "agent-git"}:
        raise LifecycleError("origin must be runtime or agent-git")

    existing = _load_records(run_dir)
    for record in existing:
        if record["path"] == str(requested_path) and record_path.name != f"{record['package']}-{record['attempt']}.json":
            raise LifecycleError("worktree path is already registered to another package attempt")

    if record_path.exists():
        previous = _read_json(record_path)
        if (
            previous.get("schema") != WORKTREE_SCHEMA
            or previous.get("package") != package
            or previous.get("attempt") != attempt
            or previous.get("origin") != origin
            or previous.get("path") != str(requested_path)
            or previous.get("state") in {"removed", "absent"}
        ):
            raise LifecycleError("package attempt already has a different or finalized worktree record")
        previous_head = previous.get("head_commit")
        if expected_head and isinstance(previous_head, str) and not previous_head.lower().startswith(expected_head.lower()):
            raise LifecycleError("package attempt is already bound to a different worktree HEAD")
        return {"state": previous["state"], "package": package, "attempt": attempt, "path": str(requested_path)}

    if not requested_path.exists():
        record = {
            "schema": WORKTREE_SCHEMA,
            "run_id": run_dir.name,
            "package": package,
            "attempt": attempt,
            "origin": origin,
            "path": str(requested_path),
            "branch": None,
            "head_commit": expected_head,
            "state": "absent",
            "reason": "runtime removed the worktree before registration; no action taken",
            "updated_at": _timestamp(),
        }
        _write_json(record_path, record)
        return {"state": "absent", "package": package, "attempt": attempt}

    entries = _worktree_entries(root)
    entry = next((item for item in entries if item.get("path") == str(requested_path)), None)
    if entry is None:
        raise LifecycleError("path is not a registered Git worktree")
    worktree_root = requested_path
    if _common_dir(worktree_root) != Path(run["repository"]).resolve():
        raise LifecycleError("worktree belongs to a different Git repository")
    head = _git(worktree_root, ["rev-parse", "HEAD"]).stdout.strip()
    if expected_head and not head.lower().startswith(expected_head.lower()):
        raise LifecycleError("worktree HEAD does not match the package hand-off")

    record = {
        "schema": WORKTREE_SCHEMA,
        "run_id": run_dir.name,
        "package": package,
        "attempt": attempt,
        "origin": origin,
        "path": str(requested_path),
        "branch": entry.get("branch"),
        "head_commit": head,
        "state": "registered",
        "reason": None,
        "updated_at": _timestamp(),
    }
    _write_json(record_path, record)
    return {"state": "registered", "package": package, "attempt": attempt, "path": str(requested_path)}


def _full_commit(root: Path, value: str) -> str:
    if not COMMIT_RE.fullmatch(value):
        raise LifecycleError("integrated head must be a hexadecimal commit ID")
    return _git(root, ["rev-parse", "--verify", f"{value}^{{commit}}"]).stdout.strip()


def complete(root: Path, run_dir: Path, package: str, attempt: int, integrated_head: str) -> dict[str, Any]:
    run = _load_run(root, run_dir)
    record_path = _record_path(run_dir, package, attempt)
    record = _read_json(record_path)
    if record.get("schema") != WORKTREE_SCHEMA or record.get("run_id") != run_dir.name:
        raise LifecycleError("worktree record schema or run ID is invalid")
    if record.get("package") != package or record.get("attempt") != attempt:
        raise LifecycleError("worktree record does not match the requested package attempt")
    if record.get("origin") not in {"runtime", "agent-git"} or not isinstance(record.get("path"), str):
        raise LifecycleError("worktree record has invalid ownership or path metadata")
    if record["path"] in set(run["baseline_paths"]):
        raise LifecycleError("refusing to complete a worktree that existed before this run")
    if record.get("state") not in {"registered", "retained", "cleanup_pending", "removed", "absent", "missing"}:
        raise LifecycleError("worktree record has an unknown lifecycle state")
    if record["state"] in {"removed", "absent", "missing"}:
        return {"state": record["state"], "package": package, "attempt": attempt, "path": record["path"]}
    if not run["cleanup_authorized"]:
        reason = "run has no recorded cleanup authorization; worktree retained"
        record.update(state="retained", reason=reason, updated_at=_timestamp())
        _write_json(record_path, record)
        return {"state": "retained", "package": package, "attempt": attempt, "path": record["path"], "reason": reason}

    integrated = _full_commit(root, integrated_head)
    if record["state"] == "cleanup_pending":
        pending_head = record.get("integrated_head")
        if not isinstance(pending_head, str) or _full_commit(root, pending_head) != integrated:
            raise LifecycleError("retry head does not match the interrupted cleanup record")

    path = Path(record["path"]).resolve()
    if str(path) != record["path"] or record["path"] in set(run["baseline_paths"]):
        reason = "registered worktree path now resolves elsewhere or belongs to the run baseline"
        record.update(state="retained", reason=reason, updated_at=_timestamp())
        _write_json(record_path, record)
        return {"state": "retained", "package": package, "attempt": attempt, "path": record["path"], "reason": reason}

    entries = _worktree_entries(root)
    entry = next((item for item in entries if item.get("path") == str(path)), None)
    if entry is None:
        if not path.exists() and record["state"] == "cleanup_pending":
            record.update(state="removed", reason=None, updated_at=_timestamp())
            _write_json(record_path, record)
            return {"state": "removed", "package": package, "attempt": attempt, "path": str(path), "recovered": True}
        record.update(
            state="missing",
            reason="Git no longer lists the registered worktree; no filesystem deletion attempted",
            updated_at=_timestamp(),
        )
        _write_json(record_path, record)
        return {"state": "missing", "package": package, "attempt": attempt, "path": str(path)}

    current_head = _git(path, ["rev-parse", "HEAD"]).stdout.strip()
    if entry.get("branch") != record.get("branch"):
        reason = "worktree branch changed after registration"
    elif current_head != record["head_commit"]:
        reason = "worktree HEAD changed after registration"
    else:
        dirty = _git(path, ["status", "--porcelain=v1", "--untracked-files=all"]).stdout
        if dirty:
            reason = "worktree has tracked or untracked changes"
        else:
            ancestry = _git(root, ["merge-base", "--is-ancestor", current_head, integrated], check=False)
            if ancestry.returncode == 0:
                reason = None
            elif ancestry.returncode == 1:
                reason = "worktree commit is not an ancestor of the integrated head"
            else:
                raise LifecycleError("Git could not determine whether the worktree commit was integrated")

    if reason:
        record.update(state="retained", reason=reason, updated_at=_timestamp())
        _write_json(record_path, record)
        return {"state": "retained", "package": package, "attempt": attempt, "path": str(path), "reason": reason}

    record.update(state="cleanup_pending", integrated_head=integrated, reason=None, updated_at=_timestamp())
    _write_json(record_path, record)

    # Deliberately omit --force: Git must reject any late uncommitted changes.
    removed = _git(root, ["worktree", "remove", str(path)], check=False)
    if removed.returncode:
        record.update(state="retained", reason="Git refused worktree removal; no forced removal attempted", updated_at=_timestamp())
        _write_json(record_path, record)
        return {"state": "retained", "package": package, "attempt": attempt, "path": str(path), "reason": record["reason"]}

    record.update(state="removed", reason=None, updated_at=_timestamp())
    _write_json(record_path, record)
    return {"state": "removed", "package": package, "attempt": attempt, "path": str(path)}


def recover(root: Path, run_dir: Path) -> dict[str, Any]:
    state = _load_run(root, run_dir)
    records = _load_records(run_dir)
    current = _worktree_entries(root)
    baseline = set(state["baseline_paths"])
    recorded = {record["path"] for record in records}
    active = [
        {
            "package": record["package"],
            "attempt": record["attempt"],
            "path": record["path"],
            "state": record["state"],
            "exists": Path(record["path"]).exists(),
            "reason": record.get("reason"),
        }
        for record in records
        if record["state"] not in {"removed", "absent"}
    ]
    unregistered = [entry for entry in current if entry.get("path") not in baseline | recorded]
    return {
        "state": "recovery_report",
        "run_id": state["run_id"],
        "registered_worktrees": active,
        "unregistered_worktrees": unregistered,
        "cleanup_performed": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository worktree root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)

    start = commands.add_parser("begin", help="record the run baseline before starting agents")
    start.add_argument("--run-dir", required=True)
    start.add_argument(
        "--authorize-cleanup",
        action="store_true",
        help="record the approved plan's opt-in to remove eligible registered package worktrees",
    )

    add = commands.add_parser("register", help="record one package worktree after its hand-off")
    add.add_argument("--run-dir", required=True)
    add.add_argument("--package", required=True)
    add.add_argument("--attempt", type=int, default=1)
    add.add_argument("--path", required=True)
    add.add_argument("--origin", choices=("runtime", "agent-git"), default="runtime")
    add.add_argument("--expected-head")

    finish = commands.add_parser("complete", help="remove a clean package worktree after integration")
    finish.add_argument("--run-dir", required=True)
    finish.add_argument("--package", required=True)
    finish.add_argument("--attempt", type=int, default=1)
    finish.add_argument("--integrated-head", required=True)

    restore = commands.add_parser("recover", help="list run-owned and newly discovered worktrees without deleting")
    restore.add_argument("--run-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        root = _repo_root(args.root)
        run_dir = _run_dir(root, args.run_dir)
        if args.command == "begin":
            result = begin(root, run_dir, args.authorize_cleanup)
        elif args.command == "register":
            result = register(root, run_dir, args.package, args.attempt, args.path, args.origin, args.expected_head)
        elif args.command == "complete":
            result = complete(root, run_dir, args.package, args.attempt, args.integrated_head)
        else:
            result = recover(root, run_dir)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except LifecycleError as exc:
        print(f"worktree lifecycle: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
