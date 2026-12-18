---
name: research-publication
description: >-
  Prepare a public release of a scientific research programme and its
  computational environment. Use when turning research code, data, or methods
  into an accessible, reproducible public release; use ci-cd-reliability-architecture
  for the delivery pipeline itself.
---

# Research Publication

Make a public research release understandable and useful to a reader who has
no private workspace, credentials, or personal context. Explain why the work is
interesting and what a reader can learn or do with it; use verification to
support that account. Keep project-specific science in the project and
reusable publication practice here.

## Establish the publication contract

Start from the intended reader tasks and the current research state. Identify
what a reader must be able to understand, access, reproduce, cite, and optionally
extend. Separate required public inputs from private or optional material.
Record any task that cannot be completed without an owner decision or external
permission; continue independent work.

For research claims, preserve the distinction between established results,
conditional derivations, hypotheses, evidence, and unresolved questions.
Publication readiness does not require the theory to be finished. Keep the
canonical scientific explanation and uncertainty in their existing owners,
not duplicated in a release checklist.

## Explain why the work is interesting

Write the public introduction for readers who do not already share the
project's vocabulary or motivation. In its opening, answer in plain language:

- What scientific or methodological question motivates the programme?
- What is the programme's distinctive research move relative to established
  approaches, and what sources support that comparison?
- What has the work learned so far, including a concrete result or useful
  negative result?
- What important question remains, and where could a reader explore, reproduce,
  or contribute next?

Describe a research aim as an aim. Do not claim novelty or superiority without
comparison evidence. Select a small number of examples from canonical reports
or executable research records. For each, connect the question, method,
observable result, scientific status, and why the result changes or narrows the
next step. A negative result can be compelling when it rules out a tempting
route or makes the remaining test clearer.

Consider the audiences that can evaluate the work from different angles. A
disciplinary researcher needs the scientific motivation, relationship to
existing work, methods, result, and open discriminator. A researcher in an
adjacent field needs the transferable question, inspectable records, and a
clear account of what is observed. If the project studies its AI research
environment, explain what the agents do and what the AI evidence may teach
independently of the physical hypothesis.

Keep uncertainty close to the claim it qualifies. Give readers a concise
account of established, conditional, and unresolved work, then explain the
programme's purpose and examples. Avoid repeating generic caveats until they
obscure the question or result. Qualification should help a reader interpret
the research, not replace the research story.

Use a cold-reader check before polishing release mechanics: can a physicist
state the research question, distinctive move, current result, and next
discriminator? Can an AI or adjacent researcher identify the experiment's
setup, observations, and contribution that remains interesting if the physical
hypothesis fails? Revise the introduction if readers can only describe the
software or its safeguards.

When an AI research environment is itself part of the research, describe its
tasks, tools, procedures, and observable records. Define what learning means
operationally and distinguish durable agent-and-workspace learning from model
weight updates or persistent internal memory. Use records to show what methods
were reused, what roles were functionally specialized, what competence changed,
and where a method transferred. Distinguish demonstrated reuse in a new task
from controlled generalization to an unseen domain. Attribute results to agent
work only when the evidence supports that attribution; an offline replay can
verify an artifact or calculation without proving that an agent produced it.

## Build the public path

Provide a clear entry point from the repository's default branch to:

- the research question, motivation, historical context, method, and current
  scientific status;
- canonical sources for theory, evidence, and unresolved issues;
- a minimal environment setup and representative reproduction path;
- public bibliographic metadata and citation information;
- optional AI-assisted continuation, with account and credential requirements
  made explicit.

Test these paths from a clean checkout that has no private archives, local
configuration, cached artifacts, or AI credentials. A private source library
may supplement research, but public reading, setup, and advertised reproduction
must not depend on it. Do not copy restricted full text into public artifacts;
metadata, access routes, and redistribution rights are separate facts.

## Support the account with evidence

Translate each reader task into executable evidence at the earliest useful
layer: documentation/configuration checks, focused tests, representative
calculations, clean environment builds, and public endpoint checks as relevant.
For each reproduced result, state its inputs, command, expected observable,
software or container identity, and scientific scope. A passing numerical check
supports only the result it actually exercises; it does not validate broader
physical interpretation.

When distributing a container or other binary artifact, make its source commit,
versioned immutable identifier, resolved base inputs, and build provenance
traceable. Verify that the published artifact can be fetched anonymously when
anonymous access is promised. Keep candidate publication distinct from an
owner-approved release; a successful build or public candidate does not grant
release authority.

## Keep the boundary honest

Inspect the repository tree, history, build context, container mounts, workflow
permissions, generated indexes, and public links for private paths, credentials,
local-only dependencies, and unintended source material. Ensure documented
isolation boundaries match the actual runtime configuration, especially where
an AI agent receives broad permissions inside a development container. State
what the boundary protects and what it does not protect; do not imply that
container isolation also protects host-mounted data.

Prefer the smallest set of release artifacts that fully supports the reader
tasks. Keep reusable release mechanics in shared tooling and scientific
interpretation, provenance, and bibliographic content in the research project.
Use `ci-cd-reliability-architecture` for artifact build/promotion design and
`continuous-improvement` when a repeated publication gap demonstrates a
reusable process improvement.
