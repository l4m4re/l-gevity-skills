# Adaptive route

The router selects a route before loading gate details. Choose the smallest route that answers the request.

| Route | Use when | Action |
|---|---|---|
| SKIP | Routine work within an understood boundary | Do the work with normal verification |
| DIRECT | One explicit gate or companion question | Load and apply that skill |
| ADAPTIVE | Responsibilities, structure, data flow, or multiple requirements may change | Select only the stages needed for the decision |
| FULL | The user explicitly asks for a full traversal | Consider each stage and briefly note why any stage does not apply |

For structural work, start with the actual goal and the minimum decision: is the proposed work necessary? Recover requirements only when they are unclear, stale, or contested. Use topology and readiness when dependencies or unresolved scope affect implementation.

Use the A.L.C.H.E.M.Y. questions as needed:

1. M — Minimum: keep, build, simplify, or drop?
2. A — Architecture: what is the simplest correct design?
3. L — Locality: where should change live?
4. C — Complexity: does the design improve the relevant structure?
5. E — Enforcement: would an executable rule prevent a real recurring failure?
6. H — Hermetic: where can the important defect be caught?
7. Y — Yield: what measured constraint limits useful work?

The usual order is M → A → L/C → E → H. Do not force a gate whose question is irrelevant. Y uses a stable post-change baseline; for a running system, measure that baseline before proposing optimization.

For consequential structural changes, preserve the L–C–L feedback: the Director and participating agents propose a topology, assess it against the relevant complexity criteria, then accept or revise it in light of that assessment. Apply E to the accepted topology. Carry this through ordinary reasoning and communication; it is a reasoning principle, not a required execution protocol or record.

For an audit, inspect the current topology first and recover intent only where the current evidence does not settle it. A removal can be the audit's remediation; a process must not block a justified deletion merely because it was not planned in advance.

A decision note is useful when it preserves a consequential choice. Keep it short and store it with the work that owns the decision. Skips do not need a separate ledger.
