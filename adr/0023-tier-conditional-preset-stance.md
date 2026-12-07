# 0023 - Tier-conditional preset stance

- Status: accepted
- Date: 2026-12-07

## Context

The Freehand paper (Zeng et al., December 2026, arXiv 2612.02442,
`reports/2026-12-06-freehand-harness-analysis.md`) measures a crossover in
harness design. Minimal harnesses — one bash tool, a prompt of about 200
words, model-edited transcripts, a cost meter — beat heavyweight
first-party harnesses on frontier models by 5.1 points on average at 49
percent lower cost. On lower-tier models from the same families the order
reverses, and the first-party harnesses win by 5.1 to 6.7 points
(Figure 5). The same DeepSeek harness that aids its flash-tier model by
5.1 points trails Freehand on the family's frontier model. Presets are a
crutch below the crossover and a cage above it.

This harness stays preset-heavy by design: the charter, the six-event
hook wiring, the feature-pipeline skill, and the contract-heavy delivery
carry decisions the paper classifies as A1 and A2 presets. The served
model on every role is glm-5.3-flash (ADR 0011). The paper tests no GLM
model, so the crossover placement for this pin is inferred, not
measured. The measured spend of the past unattended runs here is $13.12 for
session 33746924 and $56.53 for session 58eab457, priced with
`PYTHONPATH=tools/handover_telemetry tools/zai_routing_audit/.venv/bin/python -m handover_telemetry build --session <id>`
(observed).

## Decision

This harness keeps its preset-heavy stance while the served pin stays on
glm-5.3-flash. The stance binds to ADR 0011's pin: a pin move to a
frontier model re-opens this record through a superseding ADR, not
through silent drift.

The measurement bar governs harness and prompt changes from this record
on: a change reports score, cost, and runtime with per-round spread, and
changes one harness component at a time, so a delta attributes to one
cause.

The crossover probe is the named re-open path: one minimal-prompt arm
against the standard harness on real model-backed sessions, several
rounds, priced before it runs. The governed ticket-triage module is a
hand implementation with no model in its loop, so its suite carries no
round noise. The probe needs model-backed sessions.

The host side takes the unattended-loop budget gate now: a PreToolUse
hook, off by default, prices the live session through the
handover-telemetry pricing, and denies dispatches at or over
`BUDGET_GATE_CAP_USD`. The observed run distribution puts the suggested
cap between $13 and $57 per session. The operator sets the number.

## Consequences

- The preset-heavy stack stays, with a recorded reason and a named
  re-open path, instead of an unrecorded stance.
- Every harness or prompt change carries its own score, cost, and
  runtime numbers from this record on.
- The budget gate runs off by default. An operator turns it on per
  session or per host, and the hook fails open on any fault.
- A future pin move to a frontier model triggers a superseding ADR
  before any strip-down, with the crossover probe as its evidence.
