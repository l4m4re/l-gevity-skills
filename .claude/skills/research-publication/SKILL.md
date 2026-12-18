---
name: research-publication
description: >-
  Prepare a public release of a scientific research programme and its
  computational environment. Use when turning research code, data, or methods
  into an accessible, reproducible public release; use ci-cd-reliability-architecture
  for the delivery pipeline itself.
---

# Research Publication

Make the public release usable by a new reader who has no private workspace,
credentials, or personal context. Keep project-specific scientific content in
the project; this skill guides the publication boundary and evidence.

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

When an AI research environment is itself part of the research, describe its
tasks, tools, procedures, and observable records. Attribute results to agent
work only when the evidence supports that attribution; an offline replay can
verify an artifact or calculation without proving that an agent produced it.
Define what learning means operationally, distinguish it from model-weight
updates, and bound claims about specialization, competence, and transfer to the
domains and observations actually examined.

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

## Verify what readers are promised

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

Inspect the repository tree, every branch and tag, reachable history, build
context, container mounts, workflow permissions, generated indexes, and public
links for private paths, credentials, local-only dependencies, and unintended
source material. A clean default-branch tree does not clear other refs or past
commits from a repository-wide visibility change. Record which refs and history
were examined. Do not rewrite shared history or change visibility without owner
authorization; if a clean-root release is needed, prepare it as a separate
reviewable candidate.

Repository and package-registry visibility are separate settings. After
release approval, verify anonymous access to each promised endpoint, including
a fresh repository clone and an unauthenticated pull of the published image by
its immutable digest. Verify its provenance against the source commit. If a
visibility change requires an owner or administrator action, identify that
action and do not claim anonymous availability until it has been checked.

Ensure documented isolation boundaries match the actual runtime configuration,
especially where an AI agent receives broad permissions inside a development
container. State what the boundary protects and what it does not protect; do not
imply that container isolation also protects host-mounted data.

Prefer the smallest set of release artifacts that fully supports the reader
tasks. Keep reusable release mechanics in shared tooling and scientific
interpretation, provenance, and bibliographic content in the research project.
Use `ci-cd-reliability-architecture` for artifact build/promotion design and
`continuous-improvement` when a repeated publication gap demonstrates a reusable
process improvement.
