---
name: continuous-improvement
description: >-
    Reflective learning from corrections, evidence, and recurring method or tool
    signals. Use this skill to decide whether and where existing agent guidance
    or capabilities should improve.
---

# Continuous Improvement Protocol (Meta-Learning)

This protocol governs the agent's **meta-learning process** (Kaizen). It uses
meaningful successes and failures to improve the guidance or capabilities that
shape future work, without accumulating rules or process.

> **Core Directives**
>
> 1. **Automation Before Prose**: Before adding a manual instruction to a SKILL
>    document, check whether the lesson can be encoded as a test, linter,
>    schema, type, build gate, or template; `defect-shift-left` places such a
>    gate at the earliest stage that can enforce it. Observe a new check
>    failing without the rule before calling it enforced; a check never seen
>    to fail is a hypothesis, not a safeguard. If automation is infeasible or too costly,
>    record why and add the smallest useful prose rule.
> 2. **Revise Before Adding**: Before appending guidance, inspect its current
>    owner and identify why the existing instruction did not change behavior.
>    Replace, merge, or remove ineffective and superseded wording in place;
>    use Git history for prior versions, not as a reason to keep them in the
>    current skill. Add only a distinct instruction that changes an observable
>    decision.
> 3. **Root-Cause Focus**: Do not preserve a symptom as the rule. Trace the
>    error to its root cause (e.g., misunderstood framework, missing boundary
>    rule) and fix the most upstream reusable guidance.
> 4. **Single Owner, Explicit References**: Keep each rule's primary authority
>    in one SKILL. Other SKILLs may mention it briefly as a cross-reference when
>    routing users to the owner would prevent misuse.
> 5. **Operationalize Before Broadening**: For skill-library updates, add or
>    extend validation, templates, or documentation checks before broad prose changes.
>    If prose is still needed, keep the rule at the owning SKILL and route
>    siblings to it.
> 6. **Promote Before Repinning**: When a consumer project proves a reusable
>    lesson, update the canonical generic skill library first. Publish that
>    revision, then repin the consumer; keep project facts in a local overlay:
>    its project profile and other domain-specific skills.

## When to use this skill

- Triggered by user corrections, systemic failures, or regression triggers
  that are likely to recur beyond the current conversation (full catalogue in
  §1).
- Triggered when the user asks to improve, optimize, prune, or audit the skill
  library itself.
- During a sustained goal, triggered by a meaningful discovery, unexpected
  result, repeated success or detour, drift from the target, stagnation,
  regression, duplicated effort, or recurring retrieval, verification, or
  computation friction. A long-running goal alone does not require a separate
  reflection task.
- **Out of scope:** This skill dictates the _triggers, analysis, and mindset_
  for updating SKILLs. It does NOT dictate the _formatting/layout_ of the SKILLs
  (follow your project's skill-authoring conventions) nor does it define the
  architectural code rules themselves (see `architecture-guidelines`).

---

## Consumer-to-Library Promotion

When the subject is the skills themselves, or a lesson a consumer project
proved, decide in this order; the skill library's own contribution rules give
its maintenance steps:

1. **Evidence.** Name the observed failure the change prevents — a correction,
   transcript, incident, or scenario — or, from a consumer, the repeated
   successful pattern, with its verification evidence captured where it
   happened. Preferred wording, or a request to extend or complete a skill, is
   not one; without it, return a proposal with an M verdict instead of editing.
2. **Check.** Ask whether validation can catch it: frontmatter, output contract
   presence, owner/routing conflicts, template shape, or drift between copies.
3. **Owner.** Extract the smallest behavior that applies without the project
   name, private paths, roles, domain taxonomy, local commands, or provider
   assumptions, and update the one canonical generic owner in the skill
   library. Add a skill only when the capability has a distinct trigger,
   lifecycle, and output contract. Edit the owning `SKILL.md` only; sibling
   skills get cross-references unless they must make a routing decision.
4. **Never the vendored copy.** Do not overwrite a generic library from a
   consumer tree or treat byte-identical vendored files as locally owned. If a
   local emergency patch is unavoidable, mark it as temporary divergence with
   an upstream owner and remove it when the published fix is repinned or
   reinstalled.

---

## 1. Triggers for Learning

Initiate this protocol to examine and update existing `SKILL.md` files when
encountering:

| Trigger Type         | Scenario                                                                              |
| :------------------- | :------------------------------------------------------------------------------------ |
| **Correction**       | User explicitly corrects an architectural pattern, approach, or rule.                 |
| **Regression**       | A fix for one issue breaks another, indicating an undocumented system boundary.       |
| **New Pattern**      | A new, validated structural standard is successfully introduced to the codebase.      |
| **Systemic Failure** | The same class of anti-pattern or fragile workaround is attempted repeatedly, or once with high blast radius. |
| **Process Break**    | Recurring CI/CD failures or linter bottlenecks indicating a broken foundational rule. |
| **Skill Optimization** | User asks to optimize, prune, audit, or increase efficiency of the skill library itself. |

## 2. Analyze Root Cause

Determine the underlying reason before writing a new rule. Ask:

- **Missing/Ambiguous**: Was the requirement undocumented, too broad, too
  absolute, or written with the wrong force?
- **Conflict**: Did two SKILL rules contradict each other?
- **Ignored Rule**: Was a rule clear but ignored due to lack of visibility in
  the file? Improve placement or wording before promoting it to a warning block.
- **Technical Constraint**: Was the failure due to a misunderstood platform or
  framework behavior?
- **Method fit**: Which reasoning, retrieval, experiment, collaboration, or
  integration choices produced useful evidence, drift, or rework? What
  mechanism explains the outcome, and when would the approach transfer?
- **Capability gap**: Did an existing tool or source already solve the need but
  remain undiscovered, or is a demonstrated limitation still forcing manual
  work or leaving a verification gap?

## 3. Learn and improve

During long-running work, notice how the investigation method affects progress
as well as what the subject matter teaches. Learn from successful approaches,
surprises, stagnation, detours, regressions, and recurring friction. Reconsider
the approach when evidence shows that a different method could materially
improve explanation, reliability, access to knowledge, or efficiency. This
protocol governs evidence-based changes to guidance and capabilities; it is
not the open-ended meditation persona. A dispatched meditation at the natural
boundary of a working session may explore freely without being scheduled or
judged by this protocol, and can end without proposing an improvement.

When investigating a recurring problem, a successful pattern, or whether an
earlier improvement worked, selectively consult relevant execution logs, Git
history, prior decisions, and accumulated knowledge. Check whether the prior
intervention addressed the cause and whether later behavior improved; revise
earlier conclusions when new evidence warrants it. If logs are absent, state
that limit and use direct execution results and Git history instead. Keep
historical retrieval proportionate to its expected value.

Evaluate process improvements against the scenario that motivated them. Compare
the actual time and repeated work with the verification and review outcome;
retain the change only when it reduces avoidable effort without weakening
confidence. If execution logs are unavailable, say so and use direct command
results and Git history as the available evidence.

Place each durable lesson with its existing owner. Alchemy learns in its
skills: when evidence shows a transferable agent capability, update the
canonical generic skill that owns it, then update the consumer's pin. Keep
project-specific procedures and routes in the consumer's guidance.

- Domain findings belong in canonical project knowledge.
- Project-specific method belongs in project guidance.
- Tools, dependencies, and environment behavior belong with their current
  technical owner.

Before adding a rule or tool, inspect existing capabilities, libraries, data
sources, documentation, tests, and constraints. Distinguish a discoverability
gap from a missing capability. Make an existing capability easier to find at
its owner; when a concrete limitation remains, consider improving the existing
tool, adopting an established capability, or building a small reusable one.
Respect task authority, privacy, security, licensing, dependency, and
installation constraints, and make any resulting capability discoverable to
its users. If a dependency requires unavailable system privileges, prefer a
reproducible project/user-space setup when suitable or identify the owner
action; do not bypass the restriction.

Treat a method or tool improvement as a hypothesis: identify the observable
benefit and check it against the originating case or another suitable example.
Revise or stop when it does not help. Keep execution and learning in the
existing goal, knowledge owner, skill, or tool documentation; do not create a
reflection report, ledger, schedule, gate, or orchestration layer.

## 4. The Update Execution

When a skill owns the improvement:

- **Actionable Constraints**: Ensure new rules are testable, direct, scoped,
  and explicit about exceptions.
- **Review Sibling Skills**: Check existing skills to ensure you are not
  creating an ownership conflict or duplicating the rule's primary authority.
- **Eliminate Outdated Logic**: Replace or delete previous rules only when they
  contradict, overlap with, or are made obsolete by the new learning. Preserve
  useful exceptions and migration notes.
- **Maintain and Validate**: update everything that travels with the skill in
  the same change, as the library's contribution rules require; extend its
  validation when a drift pattern can be detected mechanically.

For a tool or environment improvement, follow the existing technical owner's
implementation, testing, dependency, and discoverability conventions. Changing
a skill is not a substitute for fixing a demonstrated capability gap.

## 5. Verification & Communication

Ensure the learning "sticks":

- **Verification**: If applicable, add a unit test, lint rule, schema check, or
  perform an audit showing the previous mistake is now caught earlier or made
  less likely. Do not claim structural impossibility unless an enforced gate
  guarantees it; `gate-lifecycle` keeps that gate proven after it lands. For
  skill-library changes, run the library's validation. A changed decision rule
  is a behavioral hypothesis: apply it to the originating scenario and check
  whether the failure becomes less likely without blocking valid work.
- **Communicate**: Summarize the change, its evidence, the verification, and any
  remaining judgment in the form the task calls for. Do not emit a separate
  reflection report by default.
