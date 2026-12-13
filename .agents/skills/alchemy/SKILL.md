---
name: alchemy
description: >-
  Routes structural design, refactoring, and audits through only the engineering
  questions that matter. Use explicitly with /alchemy, $alchemy, or phrases such
  as "do some alchemy" and "give this an alchemy pass". Routine local work stays
  lightweight; focused aliases select one skill, and full traversal requires an
  explicit request.
---

# Alchemy

Alchemy seeks reliable outcomes through understanding and accountability.
Technical checks can establish objectively verifiable properties; cognitive
competence enables interpretation and responsible judgment, while peer review
can assess intellectual quality. Agents choose and justify proportionate
methods, remaining accountable for meaningful results and decisions. Keep
safeguards that protect real integrity, but do not treat a successful activity
as proof of the outcome or use added enforcement as a substitute for judgment.

Use Alchemy to make a sound decision with the smallest useful amount of process.

## Route

| Request | Route |
|---|---|
| Routine local change with no design question | SKIP; use normal engineering judgment |
| One named question or alias | DIRECT; use that skill |
| Structural design, refactor, consolidation, or audit | ADAPTIVE; select the relevant requirements and A.L.C.H.E.M.Y. skills |
| Explicit "full", "all", or "walk the gates" | FULL; consider every gate and say briefly why a gate does not apply |

The aliases M, A, L, C, E, H, and Y select their matching gate. left, out, and down select their named companion practices. A focused alias stays focused unless the user asks for a broader pass.

## Adaptive work

Start from the user's goal and current project context. Ground requirements when intent or evidence is missing; use requirements topology when dependencies matter; check implementation readiness when it changes whether work should start. Then answer only the design questions the change raises: necessity (M), architecture (A), placement (L), complexity (C), enforcement (E), and verification (H).

A routine task does not need a decision trail. For substantial design work, give the key decision, its reason, the relevant evidence, and the next action. Audits start by observing the current structure before proposing changes. Use Y after a change has a stable measured baseline, or measure the baseline first for a running system.

Companion skills are selected independently when their stated triggers match. Use `fundamental-reasoning` when a task needs a causal explanation or integrated model from declared premises across several lines of evidence; it complements requirements grounding and structural design rather than replacing them. Skipping a core route does not suppress a relevant companion.

## Long-running goals

Use an existing tracked .alchemy/missions/<id>.md when it materially helps continuity. Keep the durable objective, constraints, completion conditions, current integrated understanding, open questions, and useful next action there. Keep the native Goal objective faithful to the user's defining outcome. As findings are integrated, revise the canonical knowledge owner to reflect the best current explanation, retaining evidence, assumptions, negative results, provenance, and unresolved questions. Do this during ordinary integration, not as an end-of-mission cleanup. Before adding to a long-running synthesis, inspect its current explanation and replace or consolidate overlapping or superseded content in place; add a separate section only for a distinct, reusable question or result. Git history preserves earlier versions, so current owners need not retain obsolete wording to preserve chronology. Keep execution chronology in Git history or concise run notes only when needed to reproduce work; do not let a cumulative synthesis become an append-only journal. Update the mission when steering or new evidence changes its current definition. Do not duplicate every execution step, create an event ledger, or preserve obsolete instructions as current authority.

When a native Goal is available and the uncertain path has a clear finish line, frame it as a compact completion contract: the outcome, evidence that can establish it, constraints and allowed boundaries, how to choose the next action from new evidence, and what condition requires stopping for input. Keep the objective broad enough to allow discovery and specific enough to audit. Do not use a Goal for work with no useful finish condition or for open-ended reflection. A native Goal is thread-scoped state; inspect the actual runner before relying on its restoration. In disposable or otherwise non-restoring contexts, keep project-level intent and next-step dispatch in the tracked mission or other existing durable owner.

For disposable or otherwise resumable execution, inspect the actual runner
and bootstrap before assuming a native Goal or prior conversation will be
available in the next context. Keep the tracked mission and any linked
handoff discoverable there, with a concrete next action. Receipt of a steer,
durable dispatch, and practical completion are distinct lifecycle outcomes;
the existing mission should remain the durable status owner when it can
support them.

When a dependency, source, or subquestion is unavailable, determine what part of the objective actually depends on it. If only that path is blocked, record the exact owner question, why it matters, affected work, current alternatives or disposition, and a useful independent next action in the existing mission or a linked handoff. Keep the mission active and continue other useful, authorized work; do not start work that depends on the answer or repeatedly poll the owner. Reassess the request when new evidence arrives. Escalate the whole goal only when no meaningful permitted path remains or the owner explicitly stops it. A missing source or failed route alone is not a whole-goal blocker.

At meaningful checkpoints and before declaring a broad or multi-part goal complete, compare the integrated work with the mission's full scope and completion conditions. A locally validated result is evidence toward the goal, not proof that the overall objective is complete.

For a long-running goal seeking a causal explanation, use `fundamental-reasoning` to keep local results aligned with the target and revisit the integrated model when evidence changes its foundations or reach.

During sustained work, use `continuous-improvement` when meaningful results or recurring friction call the effectiveness of the current reasoning, retrieval, experiments, collaboration, or integration into question. Update the existing method or technical owner when a concrete improvement is supported. This evidence-based improvement practice is separate from the open-ended Meditator role in [cognitive roles](../cognitive-roles/SKILL.md), which a runner may dispatch at a normal working-session boundary.

Keep run notes, command output, or source snapshots only when they help someone reproduce or review work. A short goal needs no mission file or plan.

For an active mission, continuous steering is part of the execution cycle. After each meaningful step, work package, hand-off, or review—and before starting the next—check the primary workspace's `.alchemy/incoming/<mission-id>/` for unprocessed owner steers. Integrate mission-level changes into the mission's current objective, requirements, and constraints; update the remaining plan when needed. Make one final check before completion. Keep the mission document as the current definition, not a progress report or steer log. The orchestration skill defines how to preserve originals and processing provenance.

For source-backed work, begin from the mission, linked canonical owner, or named source. Search likely owners and inspect the relevant headings or bounded passages; broaden to corpus-wide search or history when a specific evidence gap remains. Avoid dumping whole ledgers, directories, or logs when a focused query can answer the question. Use search indexes and history for navigation, then reason from the canonical readable source. This is a preference, not a required call sequence or output limit.

## Collaboration

The coordinating agent owns the goal, chooses whether delegation helps, and integrates the result. Delegate when work is independent or a separate review adds meaningful assurance. Give each agent a clear objective, relevant context, and file ownership when edits may overlap. There is no required agent count, call budget, retry count, plan schema, or handoff format.

Review important changes by examining the actual reasoning, evidence, and diff. Preserve unresolved scientific uncertainty; a test result or agent summary does not establish a scientific claim.

## Git and workspaces

Preserve existing user changes and unrelated work. A globally clean workspace is not a prerequisite. Use the primary workspace for sequential work. Add a worktree only when independent concurrent work needs branch or filesystem isolation; a new mission, branch, agent, or review alone does not justify one. Follow the orchestration skill for placement, persistence, and cleanup. Use Git to preserve coherent progress and historical context; commit and push to the active branch when the task authorizes it. Never force-push or discard work to satisfy a process gate.

## Output

Keep the report proportional. State what changed, the important decision, what verification ran, and any material limitation. Do not emit a formal stage table or verdict for work that did not need one.
