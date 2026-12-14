# Alchemy skills

Alchemy helps an engineering agent choose the design questions that matter, coordinate useful delegation, and review consequential work. It is an adaptable method, not a required checklist for every change.

Start with /alchemy in Claude Code, $alchemy in Codex, or say "do some alchemy." Routine edits stay light. Structural work uses only the relevant gates. One agent is usually enough; delegate when work is independent or another agent should review it.

## Install

Ask the coding agent to install this repository into the current project, or use one of the installers in .install/. Installers preserve existing files and write a .l-gevity sibling when a file needs a manual merge.

Claude Code uses .claude/skills/ and CLAUDE.md. Codex uses .agents/skills/ and AGENTS.md. Gemini and Grok use .agents/skills/ and their own root instruction files.

The agent adapters are optional. To install them manually, run:

    python .agents/skills/alchemy-orchestrate/scripts/init_workspace.py --runtime claude-code
    python .agents/skills/alchemy-orchestrate/scripts/init_workspace.py --runtime codex

The adapters provide a read-only reviewer and an implementer. They do not set agent budgets or require a plan or handoff. A worktree and command-evidence recorder are available when they help. Sequential work stays in the primary workspace; use an additional worktree only for concurrent isolation, at `.worktree/<name>` under that workspace.

## Use Alchemy

| Request | Action |
|---|---|
| Routine local task | Continue with normal judgment and verification |
| One focused question | Use the named gate or companion |
| Structural change or audit | Select only the relevant requirements and A.L.C.H.E.M.Y. skills |
| Explicit full traversal | Consider every gate |

The structural gates ask whether work is necessary (M), well designed (A), placed well (L), simpler (C), worth enforcing (E), and verified at the right stage (H). Y optimizes from a stable measured baseline. See the [Alchemy guide](.documentation/READ-alchemy.md).

For a long-running goal, keep current intent, useful findings, open questions, and the next action in one tracked mission. Git history preserves earlier state; do not make a new plan or report for each small task.

At each meaningful mission boundary, check `.alchemy/incoming/<mission-id>/` in the primary workspace for owner steers. Receive repository-safe tracked steers through ordinary upstream integration at commit/push boundaries; acknowledge processed tracked steers by committing their removal with any mission changes. Keep the mission document current and coherent, and preserve steer originals and processing records separately. See the [orchestration guide](.documentation/READ-alchemy-orchestrate.md) for workspace and steering details.

## Skills

| Skill | Guide |
|---|---|
| alchemy | [Guide](.documentation/READ-alchemy.md) |
| alchemy-orchestrate | [Guide](.documentation/READ-alchemy-orchestrate.md) |
| cognitive-roles | [Skill](.agents/skills/cognitive-roles/SKILL.md) |
| fundamental-reasoning | [Guide](.documentation/READ-fundamental-reasoning.md) |
| geometric-mlt-analysis | [Skill](.agents/skills/geometric-mlt-analysis/SKILL.md) |
| dream | [Skill](.agents/skills/dream/SKILL.md) |
| experimental-research | [Skill](.agents/skills/experimental-research/SKILL.md) |
| development-environment-management | [Skill](.agents/skills/development-environment-management/SKILL.md) |
| architecture-as-code | [Guide](.documentation/READ-architecture-as-code.md) |
| architecture-guidelines | [Guide](.documentation/READ-architecture-guidelines.md) |
| bring-down | [Guide](.documentation/READ-bring-down.md) |
| ci-cd-reliability-architecture | [Guide](.documentation/READ-ci-cd-reliability-architecture.md) |
| concurrency-control | [Guide](.documentation/READ-concurrency-control.md) |
| continuous-improvement | [Guide](.documentation/READ-continuous-improvement.md) |
| knowledge-intake | [Skill](.agents/skills/knowledge-intake/SKILL.md) |
| defect-shift-left | [Guide](.documentation/READ-defect-shift-left.md) |
| dependency-lifecycle | [Guide](.documentation/READ-dependency-lifecycle.md) |
| evolutionary-database-design | [Guide](.documentation/READ-evolutionary-database-design.md) |
| functionality-complexity-tradeoff | [Guide](.documentation/READ-functionality-complexity-tradeoff.md) |
| gate-lifecycle | [Guide](.documentation/READ-gate-lifecycle.md) |
| implementation-readiness | [Guide](.documentation/READ-implementation-readiness.md) |
| infrastructure-fit | [Guide](.documentation/READ-infrastructure-fit.md) |
| morphogenetic-architecture | [Guide](.documentation/READ-morphogenetic-architecture.md) |
| observability-design | [Guide](.documentation/READ-observability-design.md) |
| push-out | [Guide](.documentation/READ-push-out.md) |
| requirements-grounding | [Guide](.documentation/READ-requirements-grounding.md) |
| requirements-topology | [Guide](.documentation/READ-requirements-topology.md) |
| requirements-traceability | [Guide](.documentation/READ-requirements-traceability.md) |
| structural-simplification | [Guide](.documentation/READ-structural-simplification.md) |
| system-optimization | [Guide](.documentation/READ-system-optimization.md) |
| test-strategy | [Guide](.documentation/READ-test-strategy.md) |
| markdown-authoring | [Skill](.agents/skills/markdown-authoring/SKILL.md) |
| zero-copy-requirements | [Guide](.documentation/READ-zero-copy-requirements.md) |

Operational instructions live in .agents/skills/ and its mirrored .claude/skills/ tree.

## Contribute

Run npm test for mirror/link checks and the existing installer and optional worktree tests. See CONTRIBUTING.md. There are no transcript freshness, size-budget, mutation-test, or performance-budget requirements.
