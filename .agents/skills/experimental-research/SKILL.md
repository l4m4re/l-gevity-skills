---
name: experimental-research
description: >-
  Build and explore computational, engineering, or measured experiments when
  behavior is not fully known. Use to model, run, observe, vary, visualize, and
  revise an experiment; it complements verification and causal reasoning.
---

# Experimental research

Use experimentation to learn how a system behaves, including when no specific
expected result is known. A simulation or measurement can reveal a useful
pattern without proving that the model is complete or that nature behaves the
same way.

Start from the question or phenomenon that motivates the experiment. Read the
existing model, data, domain guidance, and nearby callers before adding a new
setup. Reuse an existing model when it can answer the question; keep the
experiment small enough that its assumptions and controls remain visible.

Make the setup runnable and alterable. Identify the system or domain, governing
relations, parameters and units, initial state, boundary or environment
conditions, numerical or measurement method, and the outputs that can answer
the question. Record only what is needed to reproduce and extend the work.
Separate physical assumptions from numerical choices, and choose resolution,
time step, regularization, and solver tolerances for the question being asked.

Run the baseline and change meaningful parameters, initial conditions, or
operating conditions. Use controls that distinguish competing explanations or
show whether an observation is robust. Check numerical sensitivity or
measurement repeatability when it affects the interpretation. Investigate
surprising, null, and failed runs when they can teach something; a failed
expectation does not by itself end exploration.

Observe the system in forms suited to its behavior. Plot measured quantities,
inspect spatial fields and trajectories, or render three-dimensional geometry
when those views expose structure that numbers alone hide. Generate views from
actual model or measurement data, label the quantities and scales, and inspect
the images or interactive results directly. If an observation suggests a new
question, change the experiment and run it. Do not treat a file existing or a
simulation completing as evidence that its behavior was understood.

Keep distinct what the model computes, what was directly observed, what follows
under the model's assumptions, and what remains a physical or engineering
hypothesis. Simulation consistency is not empirical validation. Verification
tests an expected property; exploratory experimentation can begin without a
known answer. Use verification, fundamental reasoning, or domain-specific
methods alongside this skill when the question calls for them.

Preserve reusable setup, useful data or renderings, reproduction details, and
subject-oriented findings in their existing owners when they will help future
work. Include units, important settings, numerical or measurement limits,
observations, inferences, provenance, and unresolved questions as appropriate.
Keep routine trials and regenerable outputs temporary when they add no durable
value. Avoid turning each exploratory run into a formal test, report, or new
framework.
