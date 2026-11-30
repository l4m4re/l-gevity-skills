#!/usr/bin/env python3
"""Deterministic Git-boundary tests for Alchemy worktree lifecycle management."""

from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
LIFECYCLE = REPO / ".agents/skills/alchemy-orchestrate/scripts/worktree_lifecycle.py"


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return result.stdout.strip()


class WorktreeLifecycle(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="alchemy worktree lifecycle ")
        self.addCleanup(self.temp.cleanup)
        self.scratch = Path(self.temp.name)
        self.root = self.scratch / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "--quiet", "--initial-branch=main", str(self.root)], check=True)
        git(self.root, "config", "user.name", "Alchemy Test")
        git(self.root, "config", "user.email", "alchemy-test@example.invalid")
        (self.root / "tracked.txt").write_text("base\n", encoding="utf-8")
        git(self.root, "add", "tracked.txt")
        git(self.root, "commit", "--quiet", "-m", "base")
        state_dir = self.root / ".alchemy/runs"
        state_dir.mkdir(parents=True)
        (state_dir / ".gitignore").write_text("*\n", encoding="utf-8")
        self.run_dir = ".alchemy/runs/run-1"

    def lifecycle(self, *args: str, expected_exit: int = 0) -> dict:
        result = subprocess.run(
            [sys.executable, str(LIFECYCLE), "--root", str(self.root), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, expected_exit, result.stderr or result.stdout)
        if expected_exit:
            return {}
        return json.loads(result.stdout)

    def begin(self, *, authorize_cleanup: bool = False) -> dict:
        args = ["begin", "--run-dir", self.run_dir]
        if authorize_cleanup:
            args.append("--authorize-cleanup")
        return self.lifecycle(*args)

    def add_worktree(self, package: str, *, commit: bool = True) -> tuple[Path, str]:
        path = self.scratch / "worktrees" / package
        path.parent.mkdir(parents=True, exist_ok=True)
        branch = f"alchemy/{package}/1"
        git(self.root, "worktree", "add", "--quiet", "-b", branch, str(path), "HEAD")
        if commit:
            (path / f"{package}.txt").write_text(f"{package}\n", encoding="utf-8")
            git(path, "add", f"{package}.txt")
            git(path, "commit", "--quiet", "-m", f"{package} change")
        return path, git(path, "rev-parse", "HEAD")

    def register(self, package: str, path: Path, head: str, *, attempt: int = 1) -> dict:
        return self.lifecycle(
            "register", "--run-dir", self.run_dir, "--package", package,
            "--attempt", str(attempt), "--path", str(path), "--origin", "runtime",
            "--expected-head", head,
        )

    def integrate(self, path: Path) -> str:
        branch = git(path, "branch", "--show-current")
        git(self.root, "merge", "--quiet", "--no-ff", "--no-edit", branch)
        return git(self.root, "rev-parse", "HEAD")

    def complete(self, package: str, integrated: str, *, attempt: int = 1) -> dict:
        return self.lifecycle(
            "complete", "--run-dir", self.run_dir, "--package", package,
            "--attempt", str(attempt), "--integrated-head", integrated,
        )

    def test_successful_integrated_worktree_is_removed(self) -> None:
        self.begin(authorize_cleanup=True)
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "removed")
        self.assertFalse(path.exists())
        self.assertNotIn(str(path.resolve()), git(self.root, "worktree", "list", "--porcelain"))
        self.assertIn("alchemy/P1/1", git(self.root, "branch", "--list"))

    def test_failed_run_keeps_registered_worktree_for_recovery(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)

        result = self.lifecycle("recover", "--run-dir", self.run_dir)

        self.assertFalse(result["cleanup_performed"])
        self.assertEqual(result["registered_worktrees"][0]["state"], "registered")
        self.assertTrue(path.exists())

    def test_interrupted_cleanup_retry_finishes_record_after_path_is_gone(self) -> None:
        self.begin(authorize_cleanup=True)
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)
        record_path = self.root / self.run_dir / "worktrees/P1-1.json"
        record = json.loads(record_path.read_text(encoding="utf-8"))
        record.update(state="cleanup_pending", integrated_head=integrated)
        record_path.write_text(json.dumps(record), encoding="utf-8")
        git(self.root, "worktree", "remove", str(path))

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "removed")
        self.assertTrue(result["recovered"])

    def test_repeated_registration_does_not_erase_record_when_runtime_removed_path(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        record_path = self.root / self.run_dir / "worktrees/P1-1.json"
        git(self.root, "worktree", "remove", str(path))

        result = self.register("P1", path, head)
        record = json.loads(record_path.read_text(encoding="utf-8"))

        self.assertEqual(result["state"], "registered")
        self.assertEqual(record["state"], "registered")
        self.assertEqual(record["head_commit"], head)

    def test_missing_record_does_not_remove_a_later_worktree_reusing_the_path(self) -> None:
        self.begin(authorize_cleanup=True)
        path, head = self.add_worktree("P1", commit=False)
        self.register("P1", path, head)
        git(self.root, "worktree", "remove", str(path))

        self.assertEqual(self.complete("P1", head)["state"], "missing")
        git(self.root, "worktree", "add", "--quiet", str(path), "alchemy/P1/1")

        result = self.complete("P1", head)

        self.assertEqual(result["state"], "missing")
        self.assertTrue(path.exists())
        self.assertIn(str(path.resolve()), git(self.root, "worktree", "list", "--porcelain"))

    def test_dirty_worktree_is_retained(self) -> None:
        self.begin(authorize_cleanup=True)
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)
        (path / "untracked.txt").write_text("keep\n", encoding="utf-8")

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("untracked", result["reason"])
        self.assertTrue((path / "untracked.txt").exists())

    def test_unintegrated_unique_commit_is_retained(self) -> None:
        base = git(self.root, "rev-parse", "HEAD")
        self.begin(authorize_cleanup=True)
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)

        result = self.complete("P1", base)

        self.assertEqual(result["state"], "retained")
        self.assertIn("not an ancestor", result["reason"])
        self.assertEqual(git(path, "rev-parse", "HEAD"), head)

    def test_multiple_worktrees_can_be_cleaned_concurrently(self) -> None:
        self.begin(authorize_cleanup=True)
        first_path, first_head = self.add_worktree("P1")
        second_path, second_head = self.add_worktree("P2")
        self.register("P1", first_path, first_head)
        self.register("P2", second_path, second_head)
        self.integrate(first_path)
        integrated = self.integrate(second_path)

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda package: self.complete(package, integrated), ("P1", "P2")))

        self.assertEqual([result["state"] for result in results], ["removed", "removed"])
        self.assertFalse(first_path.exists())
        self.assertFalse(second_path.exists())

    def test_repeated_cleanup_is_idempotent(self) -> None:
        self.begin(authorize_cleanup=True)
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)

        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")

    def test_user_managed_baseline_worktree_cannot_be_registered(self) -> None:
        path = self.scratch / "user worktree"
        git(self.root, "worktree", "add", "--quiet", "-b", "user/long-lived", str(path), "HEAD")
        self.begin()

        self.lifecycle(
            "register", "--run-dir", self.run_dir, "--package", "P1", "--path", str(path),
            "--origin", "runtime", expected_exit=2,
        )

        self.assertTrue(path.exists())
        self.assertIn(str(path.resolve()), git(self.root, "worktree", "list", "--porcelain"))

    def test_replaced_worktree_at_same_path_is_retained(self) -> None:
        self.begin(authorize_cleanup=True)
        path = self.scratch / "worktrees" / "P1"
        path.parent.mkdir(parents=True)
        git(self.root, "worktree", "add", "--quiet", "--detach", str(path), "HEAD")
        head = git(path, "rev-parse", "HEAD")
        self.register("P1", path, head)
        git(self.root, "worktree", "remove", str(path))
        git(self.root, "worktree", "add", "--quiet", "-b", "user/recreated", str(path), head)

        result = self.complete("P1", head)

        self.assertEqual(result["state"], "retained")
        self.assertIn("branch changed", result["reason"])
        self.assertTrue(path.exists())
        self.assertIn(str(path.resolve()), git(self.root, "worktree", "list", "--porcelain"))

    def test_symlink_retargeted_to_baseline_worktree_is_retained(self) -> None:
        baseline = self.scratch / "user worktree"
        git(self.root, "worktree", "add", "--quiet", "-b", "user/long-lived", str(baseline), "HEAD")
        self.begin(authorize_cleanup=True)
        path = self.scratch / "worktrees" / "P1"
        path.parent.mkdir(parents=True)
        git(self.root, "worktree", "add", "--quiet", "--detach", str(path), "HEAD")
        head = git(path, "rev-parse", "HEAD")
        self.register("P1", path, head)
        git(self.root, "worktree", "remove", str(path))
        try:
            path.symlink_to(baseline, target_is_directory=True)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"directory symlinks are unavailable: {exc}")

        result = self.complete("P1", head)

        self.assertEqual(result["state"], "retained")
        self.assertTrue(baseline.exists())
        self.assertIn(str(baseline.resolve()), git(self.root, "worktree", "list", "--porcelain"))

    def test_new_unregistered_worktree_is_discovered_but_not_removed(self) -> None:
        self.begin()
        path, _ = self.add_worktree("P1", commit=False)

        result = self.lifecycle("recover", "--run-dir", self.run_dir)

        self.assertEqual(result["unregistered_worktrees"][0]["path"], str(path.resolve()))
        self.assertFalse(result["cleanup_performed"])
        self.assertTrue(path.exists())

    def test_cleanup_requires_recorded_opt_in_and_can_resume_after_approval(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("no recorded cleanup authorization", result["reason"])
        self.assertTrue(path.exists())

        authorization = self.begin(authorize_cleanup=True)
        self.assertTrue(authorization["cleanup_authorized"])
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
