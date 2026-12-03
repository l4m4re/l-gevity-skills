#!/usr/bin/env python3
"""Check that the two published skill trees match and their local links resolve."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / ".agents" / "skills"
MIRROR = ROOT / ".claude" / "skills"
LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")


def files_under(root: Path) -> dict[str, Path]:
    return {
        path.relative_to(root).as_posix(): path
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }


def main() -> int:
    if not CANONICAL.is_dir() or not MIRROR.is_dir():
        print("ERROR: both .agents/skills and .claude/skills must exist", file=sys.stderr)
        return 1

    canonical = files_under(CANONICAL)
    mirror = files_under(MIRROR)
    errors = []
    for missing in sorted(canonical.keys() - mirror.keys()):
        errors.append(f".claude/skills is missing {missing}")
    for extra in sorted(mirror.keys() - canonical.keys()):
        errors.append(f".claude/skills has extra file {extra}")
    for relative in sorted(canonical.keys() & mirror.keys()):
        if canonical[relative].read_bytes() != mirror[relative].read_bytes():
            errors.append(f"skill mirror differs: {relative}")

    for skill_file in sorted(CANONICAL.rglob("SKILL.md")):
        text = skill_file.read_text(encoding="utf-8")
        if not text.startswith("---\n") or not re.search(r"^name:\s*\S+", text, re.M):
            errors.append(f"{skill_file.relative_to(ROOT)} is missing skill metadata")
        for raw in LINK.findall(text):
            target = raw.strip().split()[0].strip("<>")
            if not target or target.startswith("#"):
                continue
            parsed = urlparse(target)
            if parsed.scheme or target.startswith("//"):
                continue
            local = target.split("#", 1)[0].split("?", 1)[0]
            if local and not (skill_file.parent / local).resolve().exists():
                errors.append(f"{skill_file.relative_to(ROOT)} links to missing {target}")

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"Skills validated: {len(canonical)} mirrored files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
