#!/usr/bin/env python3
"""Exercise the disposable mission loop with a deterministic fake Codex CLI."""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / ".claude/skills/alchemy-orchestrate/scripts/codex_mission.py"
)
FAKE_CODEX = r'''#!/usr/bin/env python3
import json
import os
import sys
import time
from pathlib import Path

counter = Path(os.environ["FAKE_CODEX_COUNTER"])
turn = int(counter.read_text() or "0") + 1 if counter.exists() else 1
counter.write_text(str(turn))
prompt_log = Path(os.environ["FAKE_CODEX_PROMPTS"])
with prompt_log.open("a", encoding="utf-8") as prompts:
    prompts.write(sys.argv[-1] + "\n---TURN---\n")
mode = os.environ["FAKE_CODEX_MODE"]
mission = Path(os.environ["FAKE_MISSION_FILE"])
if mode == "loop" and turn == 2:
    mission.write_text("# Demo\nStatus: Complete\n", encoding="utf-8")
elif mode in {"pause", "escalation"}:
    value = "Paused" if mode == "pause" else "Escalation required: owner input"
    mission.write_text(f"# Demo\nStatus: {value}\n", encoding="utf-8")
elif mode == "failure":
    raise SystemExit(7)
elif mode == "reserved_failure":
    raise SystemExit(10)
elif mode == "sleep":
    time.sleep(0.5)
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 1, "output_tokens": 1}}))
print("fake stderr output", file=sys.stderr, flush=True)
'''


class DisposableMissionLoop(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root = self.base / "workspace"
        self.missions = self.root / ".alchemy/missions"
        self.missions.mkdir(parents=True)
        self.mission = self.missions / "demo.md"
        self.mission.write_text("# Demo\nStatus: Active\n", encoding="utf-8")
        self.home = self.base / "codex-home"
        self.home.mkdir()
        (self.home / "auth.json").write_text("{}", encoding="utf-8")
        self.bin = self.base / "bin"
        self.bin.mkdir()
        fake = self.bin / "codex"
        fake.write_text(FAKE_CODEX, encoding="utf-8")
        fake.chmod(0o755)
        self.counter = self.base / "turn-count"
        self.prompts = self.base / "prompts.txt"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def run_loop(self, mode: str, *, role: str = "auto", extra_env: dict[str, str] | None = None, flags: tuple[str, ...] = ()) -> subprocess.CompletedProcess[str]:
        environment = dict(os.environ)
        environment.update(
            {
                "CODEX_HOME": str(self.home),
                "FAKE_CODEX_COUNTER": str(self.counter),
                "FAKE_CODEX_MODE": mode,
                "FAKE_MISSION_FILE": str(self.mission),
                "FAKE_CODEX_PROMPTS": str(self.prompts),
                "PATH": f"{self.bin}{os.pathsep}{environment['PATH']}",
            }
        )
        if extra_env:
            environment.update(extra_env)
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root), "--mission-id", "demo", "--role", role, *flags],
            check=False,
            capture_output=True,
            text=True,
            env=environment,
            timeout=30,
        )

    def turn_count(self) -> int:
        return int(self.counter.read_text(encoding="utf-8")) if self.counter.exists() else 0

    def test_active_mission_starts_fresh_turns_until_complete(self) -> None:
        result = self.run_loop("loop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.turn_count(), 2)
        self.assertIn("Status: Complete", self.mission.read_text(encoding="utf-8"))

    def test_role_dispatch_alternates_and_meditation_gets_prior_session(self) -> None:
        result = self.run_loop("loop", extra_env={"ALCHEMY_LOG_SEGMENT_BYTES": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        prompts = self.prompts.read_text(encoding="utf-8").split("\n---TURN---\n")
        self.assertIn("cognitive role for this turn is **researcher**", prompts[0])
        self.assertIn("cognitive role for this turn is **meditator**", prompts[1])
        self.assertIn("immediately preceding completed session was turn 1 (researcher)", prompts[1])
        self.assertIn("You may explore this history if curiosity leads there", prompts[1])
        self.assertIn("It does not have to be the focus of meditation", prompts[1])
        self.assertNotIn("Read its segment files in numeric order", prompts[1])
        self.assertIn("You do not have an assigned mission task", prompts[1])
        self.assertIn("resolve clear owner steers", prompts[1])
        self.assertIn("Status:` line current", prompts[1])
        meditator_prompt = " ".join(prompts[1].split())
        self.assertNotIn("Perform the next useful coherent mission step", meditator_prompt)
        self.assertIn("Perform the next\nuseful coherent mission step", prompts[0])

    def test_explicit_reviewer_checkpoint_returns_to_researcher(self) -> None:
        first = self.run_loop("pause", extra_env={"ALCHEMY_LOG_SEGMENT_BYTES": "1"})
        self.assertEqual(first.returncode, 75, first.stderr)
        self.mission.write_text("# Demo\nStatus: Active\n", encoding="utf-8")
        second = self.run_loop("pause", role="reviewer")
        self.assertEqual(second.returncode, 75, second.stderr)
        self.assertIn("cognitive role for this turn is **reviewer**", self.prompts.read_text(encoding="utf-8"))
        prompts = self.prompts.read_text(encoding="utf-8").split("\n---TURN---\n")
        self.assertIn("immediately preceding completed session was turn 1 (researcher)", prompts[1])
        self.assertIn("Read its segment files in numeric order", prompts[1])
        reviewer_prompt = " ".join(prompts[1].split())
        self.assertIn("Independently review the current coherent work", reviewer_prompt)
        self.assertIn("existing review/disposition mechanism", reviewer_prompt)
        self.assertIn("Do not take over implementation", reviewer_prompt)
        self.assertIn("If there is no reviewable result", reviewer_prompt)
        self.assertNotIn("Perform the next useful coherent mission step", reviewer_prompt)
        self.mission.write_text("# Demo\nStatus: Active\n", encoding="utf-8")
        third = self.run_loop("pause")
        self.assertEqual(third.returncode, 75, third.stderr)
        prompts = self.prompts.read_text(encoding="utf-8").split("\n---TURN---\n")
        self.assertIn("cognitive role for this turn is **researcher**", prompts[-2])

    def test_paused_mission_stops_after_current_turn(self) -> None:
        result = self.run_loop("pause")
        self.assertEqual(result.returncode, 75, result.stderr)
        self.assertEqual(self.turn_count(), 1)

    def test_escalation_stops_after_current_turn(self) -> None:
        result = self.run_loop("escalation")
        self.assertEqual(result.returncode, 76, result.stderr)
        self.assertEqual(self.turn_count(), 1)

    def test_execution_failure_stops_without_another_turn(self) -> None:
        result = self.run_loop("failure")
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertEqual(self.turn_count(), 1)

    def test_existing_paused_mission_status_prevents_start(self) -> None:
        self.mission.write_text(
            "# Paused mission\nStatus: **Paused during maintenance.** Do not resume.\n",
            encoding="utf-8",
        )
        result = self.run_loop("loop")
        self.assertEqual(result.returncode, 75, result.stderr)
        self.assertEqual(self.turn_count(), 0)

    def test_invalid_or_ambiguous_active_status_fails_closed(self) -> None:
        for value in ("active", "Active (paused)", "Active or Paused", "Active-ish"):
            with self.subTest(value=value):
                self.mission.write_text(f"# Demo\nStatus: {value}\n", encoding="utf-8")
                result = self.run_loop("loop")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(self.turn_count(), 0)

    def test_logs_each_stream_and_finish_event_in_private_run(self) -> None:
        result = self.run_loop("pause")
        self.assertEqual(result.returncode, 75, result.stderr)
        self.assertIn("fake stderr output", result.stderr)
        runs = list((self.root / ".alchemy/logs/demo").glob("codex-mission-*"))
        self.assertEqual(len(runs), 1)
        run = runs[0]
        self.assertEqual(run.stat().st_mode & 0o777, 0o700)
        segments = list(run.glob("segment-*.log*"))
        self.assertEqual(len(segments), 1)
        self.assertTrue(segments[0].name.endswith(".log.gz"))
        self.assertEqual(segments[0].stat().st_mode & 0o777, 0o600)
        with gzip.open(segments[0], "rt", encoding="utf-8") as source:
            records = [json.loads(line) for line in source]
        self.assertTrue(any(row.get("stream") == "stdout" and "turn.completed" in row.get("text", "") for row in records))
        self.assertTrue(any(row.get("stream") == "stderr" and "fake stderr output" in row.get("text", "") for row in records))
        dispatch = next(row for row in records if row.get("event") == "role_dispatched")
        prompt = self.prompts.read_text(encoding="utf-8").split("\n---TURN---\n")[0]
        self.assertEqual(dispatch.get("prompt_sha256"), hashlib.sha256(prompt.encode("utf-8")).hexdigest())
        self.assertNotIn("prompt_text", dispatch)
        self.assertTrue(any(row.get("event") == "mission_loop_finished" and row.get("status") == "paused" for row in records))

    def test_retention_counts_but_preserves_unmanaged_log_files(self) -> None:
        log_root = self.root / ".alchemy/logs/demo"
        log_root.mkdir(parents=True)
        legacy = log_root / "legacy.log"
        legacy.write_text("existing private log\n", encoding="utf-8")
        result = self.run_loop("pause", extra_env={"ALCHEMY_LOG_RETENTION_BYTES": "1"})
        self.assertEqual(result.returncode, 75, result.stderr)
        self.assertTrue(legacy.is_file())
        self.assertIn(f"including {legacy.stat().st_size} unowned bytes", result.stderr)

    def test_steps_resume_role_handoff_across_processes(self) -> None:
        first = self.run_loop("loop", flags=("--step",))
        self.assertEqual(first.returncode, 10, first.stderr)
        self.assertEqual(self.turn_count(), 1)
        second = self.run_loop("loop", flags=("--step",))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.turn_count(), 2)
        prompts = self.prompts.read_text(encoding="utf-8").split("\n---TURN---\n")
        self.assertIn("**researcher**", prompts[0])
        self.assertIn("**meditator**", prompts[1])
        self.assertIn("immediately preceding completed session was turn 1 (researcher)", prompts[1])
        self.assertIn("You may explore this history if curiosity leads there", prompts[1])

    def test_developer_steps_do_not_alternate(self) -> None:
        first = self.run_loop("loop", flags=("--step", "--developer"))
        self.assertEqual(first.returncode, 10, first.stderr)
        second = self.run_loop("loop", flags=("--step", "--developer"))
        self.assertEqual(second.returncode, 0, second.stderr)
        prompts = self.prompts.read_text(encoding="utf-8").split("\n---TURN---\n")
        self.assertTrue(all("external experimenter" in prompt for prompt in prompts[:2]))
        self.assertNotIn("cognitive role for this turn", prompts[0])
        self.assertNotIn("cognitive role for this turn", prompts[1])

    def test_step_preserves_stop_and_failure_codes(self) -> None:
        for mode, expected in (("reserved_failure", 1), ("failure", 7), ("pause", 75), ("escalation", 76)):
            with self.subTest(mode=mode):
                self.mission.write_text("# Demo\nStatus: Active\n", encoding="utf-8")
                result = self.run_loop(mode, flags=("--step",))
                self.assertEqual(result.returncode, expected, result.stderr)

    def test_operator_pause_signal_waits_for_current_turn(self) -> None:
        environment = dict(os.environ)
        environment.update(
            {
                "CODEX_HOME": str(self.home),
                "FAKE_CODEX_COUNTER": str(self.counter),
                "FAKE_CODEX_MODE": "sleep",
                "FAKE_MISSION_FILE": str(self.mission),
                "PATH": f"{self.bin}{os.pathsep}{environment['PATH']}",
            }
        )
        process = subprocess.Popen(
            [sys.executable, str(SCRIPT), "--root", str(self.root), "--mission-id", "demo"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            env=environment,
        )
        try:
            for _ in range(100):
                if self.counter.exists():
                    break
                if process.poll() is not None:
                    self.fail("mission loop exited before its first turn")
                time.sleep(0.02)
            self.assertTrue(self.counter.exists(), "mission turn did not start")
            process.send_signal(signal.SIGUSR1)
            _stdout, stderr = process.communicate(timeout=10)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
        self.assertEqual(process.returncode, 75, stderr)
        self.assertEqual(self.turn_count(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
