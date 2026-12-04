# Alchemy: use the right amount of engineering

Alchemy routes a request to the engineering questions that can change its outcome.

| Route | Use |
|---|---|
| SKIP | Routine local work |
| DIRECT | One named gate or companion |
| ADAPTIVE | Structural change or audit; select only relevant stages |
| FULL | The user explicitly asks to walk all gates |

For structural work, start with necessity. Ground requirements when they are unclear, then use architecture, placement, complexity, enforcement, and verification only as needed. Optimization follows a stable measured baseline.

A long-running goal may use one tracked mission for its objective, current knowledge, unresolved questions, and next useful action. Do not turn each task into a plan, handoff, or ledger.

At each meaningful boundary of an active mission, check .alchemy/incoming/<mission-id>/ in the primary workspace for owner steers. Update the mission definition only when its current objectives, requirements, or constraints change; keep original steers and processing provenance separately under .local/steering/<mission-id>/.

The coordinating agent chooses whether delegation helps. Important changes benefit from independent review of the actual work. Preserve user changes and use Git for recovery and history.

[Full skill](../.claude/skills/alchemy/SKILL.md)
