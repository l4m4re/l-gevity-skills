#!/usr/bin/env python3
"""Deterministic Git-boundary tests for Alchemy worktree lifecycle management."""

from __future__ import annotations

import concurrent.futures
import hashlib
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

    def begin(self) -> dict:
        return self.lifecycle("begin", "--run-dir", self.run_dir)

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

    def codex_thread_id(self, package: str) -> str:
        return f"00000000-0000-7000-8000-0000000000{package[-1]}"

    def add_codex_worktree(
        self,
        package: str,
        *,
        commit: bool = True,
        owner_thread_id: str | None = None,
    ) -> tuple[Path, str]:
        path = self.scratch / ".codex/worktrees" / f"thread-{package}" / "repo"
        path.parent.mkdir(parents=True, exist_ok=True)
        branch = f"alchemy/{package}/1"
        git(self.root, "worktree", "add", "--quiet", "-b", branch, str(path), "HEAD")
        if owner_thread_id is None:
            owner_thread_id = self.codex_thread_id(package)
        git_dir = Path(git(path, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = path / git_dir
        (git_dir / "codex-thread.json").write_text(
            json.dumps({"version": 1, "ownerThreadId": owner_thread_id}),
            encoding="utf-8",
        )
        if commit:
            (path / f"{package}.txt").write_text(f"{package}\n", encoding="utf-8")
            git(path, "add", f"{package}.txt")
            git(path, "commit", "--quiet", "-m", f"{package} change")
        return path, git(path, "rev-parse", "HEAD")

    def register(
        self,
        package: str,
        path: Path,
        head: str,
        *,
        attempt: int = 1,
        origin: str = "runtime",
        thread_id: str | None = None,
    ) -> dict:
        args = [
            "register", "--run-dir", self.run_dir, "--package", package,
            "--attempt", str(attempt), "--path", str(path), "--origin", origin,
            "--expected-head", head,
        ]
        if thread_id is not None:
            args.extend(["--thread-id", thread_id])
        return self.lifecycle(
            *args,
        )

    def discover(
        self,
        package: str,
        head: str,
        *,
        attempt: int = 1,
        thread_id: str | None = None,
    ) -> dict:
        args = [
            "register", "--run-dir", self.run_dir, "--package", package,
            "--attempt", str(attempt), "--origin", "codex", "--expected-head", head,
        ]
        if thread_id is not None:
            args.extend(["--thread-id", thread_id])
        return self.lifecycle(
            *args,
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
        self.begin()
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
        self.begin()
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
        self.begin()
        path, head = self.add_worktree("P1", commit=False)
        self.register("P1", path, head)
        git(self.root, "worktree", "remove", str(path))

        self.assertEqual(self.complete("P1", head)["state"], "missing")
        git(self.root, "worktree", "add", "--quiet", str(path), "alchemy/P1/1")

        result = self.complete("P1", head)

        self.assertEqual(result["state"], "retained")
        self.assertIn("unowned", result["reason"])
        self.assertTrue(path.exists())
        self.assertIn(str(path.resolve()), git(self.root, "worktree", "list", "--porcelain"))
        recovery = self.lifecycle("recover", "--run-dir", self.run_dir)
        self.assertIn(str(path.resolve()), [entry["path"] for entry in recovery["unregistered_worktrees"]])

    def test_dirty_worktree_is_retained(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)
        (path / "untracked.txt").write_text("keep\n", encoding="utf-8")

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("untracked", result["reason"])
        self.assertTrue((path / "untracked.txt").exists())

    def test_ignored_uncommitted_file_is_retained(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)
        exclude = self.root / ".git/info/exclude"
        exclude.write_text("ignored.txt\n", encoding="utf-8")
        ignored = path / "ignored.txt"
        ignored.write_text("keep\n", encoding="utf-8")

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("changes", result["reason"])
        self.assertTrue(ignored.exists())

    def test_unintegrated_unique_commit_is_retained(self) -> None:
        base = git(self.root, "rev-parse", "HEAD")
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)

        result = self.complete("P1", base)

        self.assertEqual(result["state"], "retained")
        self.assertIn("not an ancestor", result["reason"])
        self.assertEqual(git(path, "rev-parse", "HEAD"), head)

    def test_worktree_head_change_after_registration_is_retained(self) -> None:
        self.begin()
        path, registered_head = self.add_worktree("P1")
        self.register("P1", path, registered_head)
        integrated = self.integrate(path)
        (path / "later.txt").write_text("later\n", encoding="utf-8")
        git(path, "add", "later.txt")
        git(path, "commit", "--quiet", "-m", "later package change")

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("HEAD changed", result["reason"])
        self.assertTrue((path / "later.txt").exists())

    def test_branch_change_after_registration_is_retained(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1", commit=False)
        self.register("P1", path, head)
        integrated = self.integrate(path)
        git(path, "switch", "--detach", "--quiet", head)

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("branch changed", result["reason"])
        self.assertTrue(path.exists())

    def test_multiple_worktrees_can_be_cleaned_concurrently(self) -> None:
        self.begin()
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
        self.begin()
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
        self.begin()
        path = self.scratch / "worktrees" / "P1"
        path.parent.mkdir(parents=True)
        git(self.root, "worktree", "add", "--quiet", "--detach", str(path), "HEAD")
        head = git(path, "rev-parse", "HEAD")
        self.register("P1", path, head)
        git(self.root, "worktree", "remove", str(path))
        git(self.root, "worktree", "add", "--quiet", "-b", "user/recreated", str(path), head)

        result = self.complete("P1", head)

        self.assertEqual(result["state"], "retained")
        self.assertIn("identity changed", result["reason"])
        self.assertTrue(path.exists())
        self.assertIn(str(path.resolve()), git(self.root, "worktree", "list", "--porcelain"))

    def test_symlink_retargeted_to_baseline_worktree_is_retained(self) -> None:
        baseline = self.scratch / "user worktree"
        git(self.root, "worktree", "add", "--quiet", "-b", "user/long-lived", str(baseline), "HEAD")
        self.begin()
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

    def test_new_codex_worktree_is_registered_without_optional_path(self) -> None:
        self.begin()
        thread_id = self.codex_thread_id("P1")
        path, head = self.add_codex_worktree("P1", owner_thread_id=thread_id)

        result = self.discover("P1", head, thread_id=thread_id)

        self.assertEqual(result["state"], "registered")
        record = json.loads((self.root / self.run_dir / "worktrees/P1-1.json").read_text(encoding="utf-8"))
        self.assertEqual(record["path"], str(path.resolve()))
        self.assertIn("identity", record)
        integrated = self.integrate(path)
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        self.assertFalse(path.exists())

    def test_codex_reported_path_still_requires_exact_spawn_agent_id(self) -> None:
        self.begin()
        thread_id = self.codex_thread_id("P1")
        path, head = self.add_codex_worktree("P1", owner_thread_id=thread_id)

        wrong_owner = self.register(
            "P1", path, head, origin="codex", thread_id=self.codex_thread_id("P2")
        )

        self.assertEqual(wrong_owner["state"], "uncertain")
        self.assertTrue(path.exists())
        self.assertFalse((self.root / self.run_dir / "worktrees/P1-1.json").exists())
        registered = self.register("P1", path, head, origin="codex", thread_id=thread_id)
        self.assertEqual(registered["state"], "registered")
        integrated = self.integrate(path)
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")

    def test_codex_orchestration_registers_integrates_verifies_and_cleans_handoff_worktree(self) -> None:
        skill_root = REPO / ".agents/skills/alchemy-orchestrate"
        orchestration = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        governance = (skill_root / "references/governance.md").read_text(encoding="utf-8")
        adapter_readme = (skill_root / "adapters/README.md").read_text(encoding="utf-8")
        codex_envelope = json.loads((skill_root / "assets/alchemy-workspace.json").read_text(encoding="utf-8"))
        codex_instructions = codex_envelope["envelopes"]["implementer"]["instructions"]
        claude_settings = json.loads((skill_root / "adapters/claude-code/settings.json").read_text(encoding="utf-8"))
        unstoppable = (skill_root / "adapters/unstoppable/pipelines/alchemy-multi-agent.yaml").read_text(encoding="utf-8")

        self.assertIn("Run governance §4 `begin` before spawning", orchestration)
        self.assertIn("register the worktree before integration", orchestration)
        self.assertIn("Immediately after integration and verification", orchestration)
        self.assertIn("Matching the head alone does not establish ownership", governance)
        self.assertIn("--expected-head <head_commit>", governance)
        self.assertIn("`ownerThreadId` equals that ID", adapter_readme)
        self.assertIn("--origin codex", adapter_readme)
        self.assertIn("agent_id` from the Codex `spawn_agent` result", adapter_readme)
        self.assertIn("--thread-id <spawn_agent.agent_id>", adapter_readme)
        self.assertIn("lead binds any Codex registration", codex_instructions)
        self.assertIn("ownerThreadId matches that ID", codex_instructions)
        self.assertFalse(any("worktree_lifecycle.py" in rule and "complete" in rule for rule in claude_settings["permissions"]["ask"]))
        self.assertNotIn("--authorize-cleanup", unstoppable)

        # This follows the Codex lead workflow: the spawn result supplies agent_id,
        # while the accepted hand-off omits optional worktree_path metadata.
        self.begin()
        agent_id = self.codex_thread_id("P1")  # returned by spawn_agent for package P1
        path, head = self.add_codex_worktree("P1", owner_thread_id=agent_id)
        handoff = {"package": "P1", "attempt": 1, "head_commit": head}
        self.assertNotIn("worktree_path", handoff)

        registration = self.discover(
            handoff["package"], handoff["head_commit"],
            attempt=handoff["attempt"], thread_id=agent_id,
        )
        self.assertEqual(registration["state"], "registered")
        integrated = self.integrate(path)
        verification = subprocess.run(
            [sys.executable, "-c", "from pathlib import Path; assert Path('P1.txt').read_text() == 'P1\\n'"],
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        self.assertEqual(verification.returncode, 0, verification.stderr)

        cleanup = self.complete(handoff["package"], integrated, attempt=handoff["attempt"])

        self.assertEqual(cleanup["state"], "removed")
        self.assertFalse(path.exists())
        self.assertIn("alchemy/P1/1", git(self.root, "branch", "--list"))

    def test_user_worktree_at_accepted_head_is_not_auto_registered_or_removed(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")

        registration = self.discover("P1", head, thread_id=self.codex_thread_id("P1"))

        self.assertEqual(registration["state"], "not_found")
        self.assertIn("spawned agent", registration["reason"])
        self.assertTrue(path.exists())
        self.assertFalse((self.root / self.run_dir / "worktrees/P1-1.json").exists())

    def test_codex_decoy_worktree_from_another_thread_is_never_registered_or_removed(self) -> None:
        self.begin()
        agent_id = self.codex_thread_id("P1")
        package_path, head = self.add_codex_worktree("P1", owner_thread_id=agent_id)
        user_path = self.scratch / ".codex/worktrees/user-thread/repo"
        user_path.parent.mkdir(parents=True, exist_ok=True)
        git(self.root, "worktree", "add", "--quiet", "-b", "user/long-lived", str(user_path), head)
        git_dir = Path(git(user_path, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = user_path / git_dir
        (git_dir / "codex-thread.json").write_text(
            json.dumps({"version": 1, "ownerThreadId": "user-thread-42"}), encoding="utf-8"
        )

        registration = self.discover("P1", head, thread_id=agent_id)

        self.assertEqual(registration["state"], "registered")
        self.assertEqual(registration["path"], str(package_path.resolve()))
        integrated = self.integrate(package_path)
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        self.assertFalse(package_path.exists())
        self.assertTrue(user_path.exists())
        self.assertIn("user/long-lived", git(self.root, "branch", "--list"))

    def test_codex_discovery_without_spawn_agent_id_preserves_worktree(self) -> None:
        self.begin()
        path, head = self.add_codex_worktree("P1")

        result = self.discover("P1", head)

        self.assertEqual(result["state"], "uncertain")
        self.assertIn("spawn result", result["reason"])
        self.assertTrue(path.exists())

    def test_ambiguous_handoff_head_keeps_all_worktrees(self) -> None:
        self.begin()
        thread_id = self.codex_thread_id("P1")
        first_path, head = self.add_codex_worktree("P1", owner_thread_id=thread_id)
        second_path = self.scratch / ".codex/worktrees/thread-two/repo"
        second_path.parent.mkdir(parents=True, exist_ok=True)
        git(self.root, "worktree", "add", "--quiet", "--detach", str(second_path), head)
        git_dir = Path(git(second_path, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = second_path / git_dir
        (git_dir / "codex-thread.json").write_text(
            json.dumps({"version": 1, "ownerThreadId": thread_id}), encoding="utf-8"
        )

        result = self.discover("P1", head, thread_id=thread_id)

        self.assertEqual(result["state"], "ambiguous")
        self.assertEqual(len(result["candidates"]), 2)
        self.assertTrue(first_path.exists())
        self.assertTrue(second_path.exists())
        self.assertFalse((self.root / self.run_dir / "worktrees/P1-1.json").exists())

    def test_auto_discovery_ignores_worktrees_already_registered_to_other_packages(self) -> None:
        self.begin()
        first_thread = self.codex_thread_id("P1")
        second_thread = self.codex_thread_id("P2")
        first_path, head = self.add_codex_worktree("P1", owner_thread_id=first_thread)
        second_path = self.scratch / ".codex/worktrees/thread-two/repo"
        second_path.parent.mkdir(parents=True, exist_ok=True)
        git(self.root, "worktree", "add", "--quiet", "--detach", str(second_path), head)
        git_dir = Path(git(second_path, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = second_path / git_dir
        (git_dir / "codex-thread.json").write_text(
            json.dumps({"version": 1, "ownerThreadId": second_thread}), encoding="utf-8"
        )
        self.register("P1", first_path, head, origin="codex", thread_id=first_thread)

        result = self.discover("P2", head, thread_id=second_thread)

        self.assertEqual(result["state"], "registered")
        self.assertEqual(result["path"], str(second_path.resolve()))
        integrated = self.integrate(first_path)
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        self.assertEqual(self.complete("P2", integrated)["state"], "removed")

    def test_no_matching_handoff_head_reports_no_cleanup(self) -> None:
        self.begin()
        path, package_head = self.add_codex_worktree("P1")
        head = git(self.root, "rev-parse", "HEAD")

        result = self.discover("P1", head, thread_id=self.codex_thread_id("P1"))

        self.assertEqual(result["state"], "not_found")
        self.assertIn("no Codex worktree will be inferred", result["reason"])
        self.assertNotEqual(package_head, head)
        self.assertTrue(path.exists())

    def test_removed_record_path_reuse_is_reported_as_unregistered(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1", commit=False)
        self.register("P1", path, head)
        integrated = self.integrate(path)
        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        git(self.root, "worktree", "add", "--quiet", "--detach", str(path), head)

        result = self.lifecycle("recover", "--run-dir", self.run_dir)

        self.assertEqual(result["registered_worktrees"], [])
        self.assertEqual(result["unregistered_worktrees"][0]["path"], str(path.resolve()))
        self.assertIn("old record", result["unregistered_worktrees"][0]["reason"])
        completed = self.complete("P1", integrated)
        self.assertEqual(completed["state"], "retained")
        self.assertTrue(path.exists())

    def test_same_path_branch_and_head_with_new_git_identity_is_retained(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1", commit=False)
        self.register("P1", path, head)
        integrated = self.integrate(path)
        git(self.root, "worktree", "remove", str(path))
        git(self.root, "worktree", "add", "--quiet", str(path), "alchemy/P1/1")

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("identity changed", result["reason"])
        self.assertEqual(git(path, "branch", "--show-current"), "alchemy/P1/1")
        self.assertEqual(git(path, "rev-parse", "HEAD"), head)
        self.assertTrue(path.exists())

    def test_legacy_false_authorization_metadata_does_not_block_safe_cleanup(self) -> None:
        self.begin()
        run_path = self.root / self.run_dir / "worktrees.json"
        state = json.loads(run_path.read_text(encoding="utf-8"))
        self.assertNotIn("cleanup_authorized", state)
        state["cleanup_authorized"] = False
        run_path.write_text(json.dumps(state), encoding="utf-8")
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)

        self.assertEqual(self.complete("P1", integrated)["state"], "removed")
        self.assertFalse(path.exists())

    def test_cleanup_approval_flag_is_not_exposed(self) -> None:
        result = subprocess.run(
            [sys.executable, str(LIFECYCLE), "--root", str(self.root), "begin", "--help"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("--authorize-cleanup", result.stdout)

    def test_legacy_worktree_record_without_identity_is_preserved(self) -> None:
        self.begin()
        path, head = self.add_worktree("P1")
        self.register("P1", path, head)
        integrated = self.integrate(path)
        record_path = self.root / self.run_dir / "worktrees/P1-1.json"
        record = json.loads(record_path.read_text(encoding="utf-8"))
        record.pop("identity")
        record_path.write_text(json.dumps(record), encoding="utf-8")

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("identity was not recorded", result["reason"])
        self.assertTrue(path.exists())

    def test_codex_ownership_metadata_change_after_registration_is_retained(self) -> None:
        self.begin()
        path, head = self.add_codex_worktree("P1")
        self.assertEqual(
            self.discover("P1", head, thread_id=self.codex_thread_id("P1"))["state"], "registered"
        )
        integrated = self.integrate(path)
        git_dir = Path(git(path, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = path / git_dir
        (git_dir / "codex-thread.json").write_text(
            json.dumps({"version": 1, "ownerThreadId": "different-thread"}), encoding="utf-8"
        )

        result = self.complete("P1", integrated)

        self.assertEqual(result["state"], "retained")
        self.assertIn("identity changed", result["reason"])
        self.assertTrue(path.exists())

    def test_simulated_codex_goal_resume_replays_no_steering_and_runs_lifecycle(self) -> None:
        """Simulate a reconstructed Goal context; this does not launch Codex."""
        alchemy = (REPO / ".agents/skills/alchemy/SKILL.md").read_text(encoding="utf-8")
        orchestration = (REPO / ".agents/skills/alchemy-orchestrate/SKILL.md").read_text(encoding="utf-8")
        governance = (REPO / ".agents/skills/alchemy-orchestrate/references/governance.md").read_text(encoding="utf-8")
        contracts = (REPO / ".agents/skills/alchemy-orchestrate/references/contracts.md").read_text(encoding="utf-8")
        adapter = (REPO / ".agents/skills/alchemy-orchestrate/adapters/README.md").read_text(encoding="utf-8")
        codex_profile = json.loads(
            (REPO / ".agents/skills/alchemy-orchestrate/assets/alchemy-workspace.json").read_text(encoding="utf-8")
        )
        unstoppable = (REPO / ".agents/skills/alchemy-orchestrate/adapters/unstoppable/pipelines/alchemy-multi-agent.yaml").read_text(encoding="utf-8")

        self.assertIn("## Goal Mission Lifecycle", alchemy)
        self.assertIn("SHA-256 of the whitespace-normalized instruction", alchemy)
        self.assertIn("mission_ref", orchestration)
        self.assertIn("reload the current mission and checkpoint first", orchestration)
        self.assertIn("The plan digest is historical", orchestration)
        self.assertIn("register the worktree before integration", orchestration)
        self.assertIn("tracked `.alchemy/missions/<id>.md`", governance)
        self.assertIn("`mission_ref`", contracts)
        self.assertIn("Long-running Goal mission", adapter)
        self.assertIn("agent_id` from the Codex `spawn_agent` result", adapter)
        self.assertIn("omit it only for short Goals or a bootstrap plan before its mission exists", adapter)
        for role in ("analyst", "implementer"):
            self.assertIn("Treat the mission as read-only", codex_profile["envelopes"][role]["instructions"])
        self.assertIn("resume from the current mission and checkpoint before historical iteration records", unstoppable)
        self.assertIn("if `mission_ref` is present, confirm it matches the mission snapshot", unstoppable)
        self.assertIn("If absent, inspect tracked missions", unstoppable)
        self.assertIn("worktree_lifecycle.py --root . begin", unstoppable)
        self.assertIn("worktree_lifecycle.py --root . complete", unstoppable)

        mission_path = self.root / ".alchemy/missions/campaign.md"
        mission_path.parent.mkdir(parents=True)
        mission_path.write_text(
            "# Campaign\n\n"
            "## Effective constraints\n"
            "- C1 [active]: Source documents require approval before editing.\n\n"
            "## One-time actions\n"
            "- A1 [pending]: Add one accepted review note to reviewed.txt.\n\n"
            "## Steering ledger\n"
            "| Event key | Scope | State | Effect | Supersedes |\n"
            "| --- | --- | --- | --- | --- |\n\n"
            "## Latest checkpoint\n"
            "- Iteration: I1\n"
            "- Verified commit: initial\n"
            "- Next action: apply steering and complete A1\n",
            encoding="utf-8",
        )
        git(self.root, "add", ".alchemy/missions/campaign.md")
        git(self.root, "commit", "--quiet", "-m", "Add campaign mission")

        mission_ref = {
            "id": "campaign",
            "path": ".alchemy/missions/campaign.md",
            "sha256": hashlib.sha256(mission_path.read_bytes()).hexdigest(),
            "iteration": "I1",
        }
        approved_plan = {"mission_ref": mission_ref.copy()}

        persistent_instruction = "Reviewed source consolidation may proceed without another approval."
        one_time_instruction = "Add one accepted review note to reviewed.txt."

        def event_key(instruction: str) -> str:
            normalized = " ".join(instruction.split())
            return "sha256:" + hashlib.sha256(normalized.encode("utf-8")).hexdigest()

        self.assertEqual(event_key("  same\t instruction\n"), event_key("same instruction"))

        def apply_persistent(instruction: str) -> bool:
            key = event_key(instruction)
            content = mission_path.read_text(encoding="utf-8")
            effect = "- C2 [active]: Reviewed source consolidation may proceed without another approval."
            if key in content or effect in content:
                return False
            content = content.replace(
                "- C1 [active]: Source documents require approval before editing.",
                "- C1 [superseded by S1]: Source documents require approval before editing.\n"
                "- C2 [active]: Reviewed source consolidation may proceed without another approval.",
                1,
            )
            content = content.replace(
                "| --- | --- | --- | --- | --- |\n",
                "| --- | --- | --- | --- | --- |\n"
                f"| `{key}` | persistent | applied | Reviewed consolidation is allowed | C1 |\n",
                1,
            )
            mission_path.write_text(content, encoding="utf-8")
            return True

        self.assertTrue(apply_persistent(persistent_instruction))
        first_mission_digest = hashlib.sha256(mission_path.read_bytes()).hexdigest()
        self.assertNotEqual(first_mission_digest, approved_plan["mission_ref"]["sha256"])
        self.assertEqual(approved_plan["mission_ref"], mission_ref)
        self.assertIn("plan digest is historical", orchestration)

        # Simulated context reconstruction within I1 reloads current state. The
        # old plan reference stays immutable, and an effect without its event
        # ledger row is still not reapplied.
        resumed_after_steering = mission_path.read_text(encoding="utf-8")
        self.assertIn("C2 [active]: Reviewed source consolidation", resumed_after_steering)
        self.assertFalse(apply_persistent(persistent_instruction))
        event_row = (
            f"| `{event_key(persistent_instruction)}` | persistent | applied | "
            "Reviewed consolidation is allowed | C1 |"
        )
        without_event = resumed_after_steering.replace(event_row + "\n", "")
        mission_path.write_text(without_event, encoding="utf-8")
        self.assertFalse(apply_persistent(persistent_instruction))
        self.assertEqual(mission_path.read_text(encoding="utf-8"), without_event)
        mission_path.write_text(resumed_after_steering, encoding="utf-8")

        executions = 0

        def accept_pending_action() -> bool:
            nonlocal executions
            content = mission_path.read_text(encoding="utf-8")
            if "A1 [complete]" in content:
                return False
            action = "Reviewed consolidation accepted.\n"
            note_path = self.root / "reviewed.txt"
            if note_path.exists():
                if note_path.read_text(encoding="utf-8") != action:
                    return False
            else:
                note_path.write_text(action, encoding="utf-8")
                executions += 1
            evidence = hashlib.sha256(note_path.read_bytes()).hexdigest()
            content = content.replace(
                "- A1 [pending]: Add one accepted review note to reviewed.txt.",
                f"- A1 [complete]: Add one accepted review note to reviewed.txt. Evidence: sha256:{evidence}.",
                1,
            )
            content = content.replace(
                "| --- | --- | --- | --- | --- |\n",
                "| --- | --- | --- | --- | --- |\n"
                f"| `{event_key(one_time_instruction)}` | one-time | completed | A1 accepted | — |\n",
                1,
            )
            content = content.replace(
                "- Verified commit: initial\n- Next action: apply steering and complete A1",
                "- Verified commit: pending mission checkpoint commit\n"
                "- Completed: persistent steering S1 and one-time action A1\n"
                "- Evidence: reviewed.txt sha256 recorded on A1\n"
                "- Remaining: run I2 package and verification\n"
                "- Next action: resume I2 from this mission",
                1,
            )
            mission_path.write_text(content, encoding="utf-8")
            return True

        self.assertTrue(accept_pending_action())
        # Simulate interruption after the one-time effect but before its
        # completion marker was persisted; resume records evidence without
        # running the effect a second time.
        mission_path.write_text(resumed_after_steering, encoding="utf-8")
        self.assertTrue(accept_pending_action())
        self.assertEqual(executions, 1)
        git(self.root, "add", ".alchemy/missions/campaign.md", "reviewed.txt")
        git(self.root, "commit", "--quiet", "-m", "Record accepted campaign steering")

        # A fresh reader gets only the current mission and does not inherit the
        # previous process's variables or history.
        resumed_mission = mission_path.read_text(encoding="utf-8")
        self.assertIn("C1 [superseded by S1]", resumed_mission)
        self.assertIn("C2 [active]: Reviewed source consolidation", resumed_mission)
        self.assertIn(f"`{event_key(persistent_instruction)}`", resumed_mission)
        self.assertIn("A1 [complete]", resumed_mission)
        self.assertIn("resume I2 from this mission", resumed_mission)
        self.assertFalse(apply_persistent(persistent_instruction))
        self.assertFalse(accept_pending_action())
        self.assertEqual(executions, 1)
        self.assertEqual((self.root / "reviewed.txt").read_text(encoding="utf-8"), "Reviewed consolidation accepted.\n")

        iteration_2_ref = {
            "id": mission_ref["id"],
            "path": mission_ref["path"],
            "sha256": hashlib.sha256(mission_path.read_bytes()).hexdigest(),
            "iteration": "I2",
        }
        self.assertNotEqual(iteration_2_ref["sha256"], mission_ref["sha256"])
        iteration_2_plan = {"mission_ref": iteration_2_ref.copy()}

        # Continue through the normal Codex package path with a fresh iteration.
        self.begin()
        spawn_result = {"agent_id": self.codex_thread_id("P1")}
        agent_id = spawn_result["agent_id"]
        path, head = self.add_codex_worktree("P1", owner_thread_id=agent_id)
        handoff = {"package": "P1", "attempt": 1, "head_commit": head}
        self.assertNotIn("worktree_path", handoff)
        registration = self.discover(
            handoff["package"], handoff["head_commit"],
            attempt=handoff["attempt"], thread_id=agent_id,
        )
        self.assertEqual(registration["state"], "registered")
        integrated = self.integrate(path)
        verification = subprocess.run(
            [sys.executable, "-c", "from pathlib import Path; assert Path('P1.txt').read_text() == 'P1\\n'"],
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        self.assertEqual(verification.returncode, 0, verification.stderr)
        checkpoint = resumed_mission.replace(
            "- Iteration: I1\n- Verified commit: pending mission checkpoint commit\n"
            "- Completed: persistent steering S1 and one-time action A1\n"
            "- Evidence: reviewed.txt sha256 recorded on A1\n"
            "- Remaining: run I2 package and verification\n"
            "- Next action: resume I2 from this mission",
            f"- Iteration: I2\n- Verified commit: {integrated}\n"
            "- Completed: P1 integrated and verified\n"
            "- Evidence: P1.txt verification passed (exit 0)\n"
            "- Remaining: none\n- Next action: none",
            1,
        )
        self.assertNotEqual(checkpoint, resumed_mission)
        mission_path.write_text(checkpoint, encoding="utf-8")
        git(self.root, "add", ".alchemy/missions/campaign.md")
        git(self.root, "commit", "--quiet", "-m", "Checkpoint campaign iteration two")
        integrated_with_checkpoint = git(self.root, "rev-parse", "HEAD")
        cleanup = self.complete(
            handoff["package"], integrated_with_checkpoint, attempt=handoff["attempt"]
        )
        self.assertEqual(cleanup["state"], "removed")
        self.assertFalse(path.exists())
        self.assertIn("alchemy/P1/1", git(self.root, "branch", "--list"))
        self.assertIn("- Iteration: I2", mission_path.read_text(encoding="utf-8"))
        self.assertEqual(iteration_2_plan["mission_ref"], iteration_2_ref)
        self.assertNotEqual(
            hashlib.sha256(mission_path.read_bytes()).hexdigest(),
            iteration_2_plan["mission_ref"]["sha256"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
