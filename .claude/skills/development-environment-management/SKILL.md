---
name: development-environment-management
description: >-
  Keep an authorized development environment usable and reproducible when a
  tool is missing, installation or execution fails, or provisioning has drifted.
  Use for practical environment changes that should work now and after rebuild.
---

# Development environment management

Take responsibility for the health and reproducibility of the development
environment needed for the current work. Start from the concrete tool or
execution need; do not turn routine setup into an inventory or maintenance
project.

Inspect the environment that will run the work and the project's actual
provisioning owner before changing anything. Confirm the active user, shell,
interpreter, package manager, relevant versions, and permission boundary. Read
the Dockerfile, environment manifest, lockfile, setup script, or other source
that really provisions this environment. A live installation and a durable
provisioning change belong together when the tool is needed beyond a temporary
trial.

Choose a compatible stable tool version using its authoritative release source
and the project's supported runtime. Preserve intentional forks, local edits,
version constraints, and existing package ownership. Use the ecosystem's
package manager and the least broad installation scope that can satisfy the
need. Use administrative privileges only when the authorized environment and
the task require them. Do not infer permission to administer a host, another
container, a production service, or an external account from access to the
current development environment.

Install or configure the tool so work can continue in the current environment,
then verify it by using it for the actual task. Update the existing provisioning
owner with a suitable reproducible identity and settings; do not create a
second recipe when the project already has a canonical one. Check that the
change fits the project's existing environment and dependency conventions.

When practical, verify the provisioning definition in a fresh environment
without disrupting active work. Do not rebuild a live environment underneath
other work. If a fresh build cannot be run, state the precise condition and
owner-controlled check that remain. A manifest edit alone does not establish
that provisioning succeeds.

Diagnose failures at their real boundary, such as a different interpreter,
missing executable, incompatible dependency, permission mismatch, stale
environment, or failed provisioning step. Clean up only resources owned by the
current task after preserving useful evidence. Coordinate with adjacent
capabilities: `bring-down` decides whether to adopt a capability, this skill
manages an authorized development environment, `dependency-lifecycle` owns
decisions for dependencies already adopted, `infrastructure-fit` owns
foundational infrastructure choices, and `alchemy-orchestrate` owns delegated
workspace coordination. Keep those responsibilities separate and the
operation proportional to the need.
