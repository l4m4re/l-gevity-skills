# Continuous improvement: fix the cause of repeat mistakes

This skill turns recurring failures, successful patterns, and meaningful signals during sustained work into better agent instructions or capabilities. Use it when evidence suggests the current method, retrieval, verification, collaboration, or integration practice should change—not only after a user correction.

## Core concepts

Fixing an instance restores the immediate result. Fixing the rule changes what happens next time. Diagnose the gap before adding another instruction:

- **Missing:** no rule covered the case.
- **Ambiguous:** the wording allowed competing readings.
- **Conflicting:** two instructions pointed in different directions.
- **Ignored:** the rule was hard to find or lacked enforcement.
- **Misunderstood:** assumptions about the system were wrong.

Prefer prevention through types or schemas, then automatic checks, then guidance at the point of use. Use prose when the judgment cannot be encoded. Each rule needs one authoritative home.

```mermaid
flowchart LR
    M["Meaningful method signal"] --> G["Find the method or capability gap"]
    G --> F["Improve its existing owner"] --> V["Check the intended effect"]
```

## Apply it

1. Capture the concrete failure or successful approach and identify which method or system behavior explains it. For recurring patterns or an assessment of an earlier improvement, consult relevant logs, Git history, prior decisions, and accumulated knowledge; check whether the prior change addressed the cause and whether later behavior improved. Keep retrieval proportionate. Check whether the lesson is transferable rather than a one-off.
2. Check whether friction reflects an undiscovered existing capability or a real limitation. Place lessons with their canonical knowledge, project guidance, generic skill, or technical owner.
3. Make the smallest durable correction. Tighten or replace existing guidance before adding more, and verify a method/tool improvement against the case that motivated it. Keep reflection proportional; no separate report or ledger is required.

## Project example

An agent repeatedly reads the clock inside invoice calculations despite a purity guideline. If an enforceable dependency check can catch that access, add it and prove the old code fails. If the problem is unclear skill wording, replace the vague rule with a concrete input/output example and replay the task.

> `$continuous-improvement` This agent keeps mixing database access into pure calculations. Find the rule gap and make the smallest reusable correction.

[Full skill](../.claude/skills/continuous-improvement/SKILL.md) · [Detailed diagram](continuous_improvement.svg)

<!-- skill-revision: 113aa1ae2c66 -->
