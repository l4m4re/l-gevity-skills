---
name: fundamental-reasoning
description: >-
  Build and revise causal explanations from a system's stated premises and
  accumulated evidence. Use when cross-domain discovery or synthesis is needed
  to connect findings into a coherent model; not for routine calculation or
  implementation planning alone.
---

# Fundamental Reasoning

Use this skill when the task is to explain how or why a system works, especially
when several individually valid results need to form one account. The deliverable
is a useful explanation, not a required report format.

## Reason from the target

Keep the original question visible as local work proceeds. Choose subproblems
whose possible results can clarify the target or distinguish plausible
accounts. A proxy, comparator, or implementation can still be useful for
exploration when its relationship to the target is kept explicit.

Separate the direction of explanation:

- **Premises** are the declared starting conditions. Treat them as provisional:
  identify what supports them and what observation could challenge or revise
  them.
- **Observations** are what sources, measurements, or behavior show.
- **Derived consequences** follow from stated premises and a valid chain of
  reasoning.
- **Effective descriptions** summarize behavior within a known domain; they may
  work without identifying the underlying mechanism.
- **Comparators** are external or conventional models used to test a limited
  consequence. Keep their assumptions attached and do not silently make them
  premises of the target explanation.

Move freely in either direction through the relationships. Derive forward
from premises, work backward from a known outcome, and compare sideways across
related results. During exploration, algebraic rearrangement, factorization,
dimensional or numerical scale estimates, and alternative geometric
interpretations can reveal useful candidate connections before one is uniquely
derived. Treat a measured value, known constant, or desired behavior used this
way as an explicit input, calibration, or diagnostic constraint; do not also
count it as an independently predicted output. A closed network of relations
can reveal consistency, contradiction, redundancy, a missing scale, or a
missing physical link. Closure is useful structure, but it does not by itself
provide independent validation.

Search accumulated knowledge across disciplines, abstraction levels, and
earlier investigations, including negative findings. Use textual search and,
when available, knowledge graphs, dependency maps, and cross-references
together. Follow incoming and outgoing relations, shared dependencies, indirect
connections, and unresolved or apparently disconnected findings. Treat those
links as routes to inspect and sources of hypotheses, never as evidence by
themselves. This exploration can uncover a better question than the one first
posed.

Reason deductively, inductively, and abductively. Derive consequences from
stated premises; infer patterns from observations across cases; and propose
candidate mechanisms that could explain several otherwise disconnected
findings. Keep abductive explanations provisional: work out what each predicts,
compare competing accounts, and seek observations or derivations that could
distinguish or disconfirm them. Synthesize results to generate and revise
explanatory hypotheses, not only to summarize completed analyses; preserve
asymmetries, negative results, counterevidence, and unresolved bridges.

Build a coherent mental model of the relevant entities, states, geometry,
dynamics, flows, boundaries, and interactions. Use visual or geometric
reasoning, diagrams, analogies, and cross-domain mechanisms when they clarify
that model, then check whether the transferred mechanism actually fits. Ask
why a structure arises and persists, and what selects it over alternatives.
Before introducing another entity, field, parameter, or constraint, test
whether the observed behavior can emerge from mechanisms already supported by
the evidence; add complexity when demonstrated limitations require it. Prefer
the fewest added mechanisms that explain the evidence, but do not protect a
favored premise from counterevidence.

When distinct but individually valid descriptions resist integration, check
whether the original decomposition, approximation, or linearization removed a
relationship needed to explain the whole system. Reconstruct the coupled
system and identify what shared state, variable coefficients, transport,
constraints, or boundaries the reduced descriptions omit before adding
downstream mechanisms to reconnect them. Mathematical decomposition does not
establish physical independence; a shared operator or identity does not by
itself establish a physical coupling law. Derive either conclusion from the
complete system and its evidence.

Mathematical consistency, dimensional agreement, geometric resemblance, and a
successful simulation can support a consequence without establishing a physical
or causal mechanism. Establish that the model answers the target question before
refining its numerical implementation. Revisit the whole explanation when a new
result changes its foundations or explanatory reach.

## Example applications

- In a physical theory, matching a measured dimension or value with a geometric
  factor does not establish that the factor is the carrier or mechanism. Derive
  the observable from a common structure and identify a measurement that can
  distinguish that account from a conventional comparator.
- In a service incident, a retry policy may correlate with recovery while
  backpressure or exhausted downstream capacity explains the same symptoms.
  Model the request flow and compare a discriminating observation before tuning
  retry counts or treating a successful replay as a root-cause explanation.

## Useful result

Explain the target through a coherent causal or structural model, with the
evidence and premises it depends on, the alternatives or contradictions that
remain, and the next observation or derivation that would most change confidence.
Fit that explanation to the user's requested form; do not create a mandatory
reasoning ledger.
