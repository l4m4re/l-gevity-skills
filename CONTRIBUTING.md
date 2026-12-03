# Contributing

This repository publishes reusable engineering skills.

## Source and distribution

- Edit skills in .agents/skills/.
- Keep .claude/skills/ as an exact copy of that tree.
- Keep project-specific paths and policies in the consuming project.
- Update the installer templates when an adapter changes.

## Changes

Fix a real problem in the smallest owning skill or tool. Prefer clear instructions and useful code over another schema, report, benchmark, or approval step. Keep methods in their owning skill and link to it from the README instead of duplicating a second specification.

Preserve reusable safety and workspace behavior. Do not add fixed agent budgets or mandatory handoff formats.

Run the existing relevant checks:

- npm run validate checks the skills mirror and internal links.
- npm run test:worktrees exercises optional worktree handling.
- npm run test:installers exercises installation and removal.
- npm test runs those checks together.

Do not run unrelated model scenarios or performance benchmarks for a text change.
