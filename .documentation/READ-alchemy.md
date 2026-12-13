# Alchemy: use the right amount of engineering

Alchemy routes a request to the engineering questions that can change its outcome.

| Route | Use |
|---|---|
| SKIP | Routine local work |
| DIRECT | One named gate or companion |
| ADAPTIVE | Structural change or audit; select only relevant stages |
| FULL | The user explicitly asks to walk all gates |

For structural work, start with necessity. Ground requirements when they are unclear, then use architecture, placement, complexity, enforcement, and verification only as needed. Optimization follows a stable measured baseline.

Use `fundamental-reasoning` when the task needs a causal explanation or a coherent model derived from premises and evidence across multiple results. Keep premises, observations, derived consequences, effective descriptions, and comparator assumptions distinct; reassess local work against the original question.

A long-running goal may use one tracked mission for its objective, current integrated understanding, unresolved questions, and next useful action. Integrate findings into their canonical knowledge owner as work proceeds; retain evidence, assumptions, negative results, provenance, and uncertainty. Use Git history for earlier formulations instead of making a current synthesis an append-only journal. For explanatory work, use `fundamental-reasoning` to connect local results to the target and revisit the model as evidence changes. Do not turn each task into a plan, handoff, or ledger.

During sustained work, use `continuous-improvement` when meaningful outcomes or recurring friction suggest the current investigative or integration method should change. Keep that reflection proportionate, place lessons with their existing owners, and do not create a parallel report or goal.

For source-backed work, start from the mission, linked canonical owner, or named source. Search likely owners and inspect relevant headings or bounded passages; broaden to corpus-wide search or history when a specific evidence gap remains. Avoid dumping whole ledgers, directories, or logs when a focused query can answer the question. Treat indexes and history as navigation, then reason from the canonical readable source. This is a preference, not a required call sequence or output limit.

At each meaningful boundary of an active mission, check .alchemy/incoming/<mission-id>/ in the primary workspace for owner steers. Update the mission definition only when its current objectives, requirements, or constraints change; keep original steers and processing provenance separately under .local/steering/<mission-id>/.

The coordinating agent chooses whether delegation helps. Important changes benefit from independent review of the actual work. Preserve user changes and use Git for recovery and history.

[Full skill](../.claude/skills/alchemy/SKILL.md)
