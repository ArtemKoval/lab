---
name: budget-gate
description: Work with the budget gate, the static spend ceiling for unattended agent loops. Use this skill when a dispatch gets denied by budget-gate, when the user asks about the session spend cap, when an unattended loop needs a spend stop, or when the gate needs a cap value set from the observed run distribution. Gives the env seam, the pricing command, and the off-by-default rule.
---

# budget-gate

The budget gate denies `Task`, `Agent`, and `Workflow` dispatches while
the current session's spend sits at or over `BUDGET_GATE_CAP_USD`. The
hook `.claude/hooks/budget-gate.sh` runs on PreToolUse and prices the
live session through the handover-telemetry pricing
(`tools/budget_gate` over `tools/handover_telemetry`).

## The off-by-default rule

The gate is off while `BUDGET_GATE_CAP_USD` is unset. An unset cap makes
the hook exit 0 before any import, so an ordinary session pays nothing
for it. Turn the gate on only for an unattended loop:

```bash
export BUDGET_GATE_CAP_USD=30
```

## The cap value

The observed distribution of the past unattended runs (the
process-issues sessions) is $13.12 and $56.53 per session
(ADR 0023). A cap of `30` sits between the observed runs. Raise the cap
mid-run by exporting a higher value before the next dispatch.

## When a dispatch gets denied

The refusal carries the session spend, the cap, and the escape. Two
roads: stop the unattended loop, or raise `BUDGET_GATE_CAP_USD` and
retry the dispatch. The gate compares at-or-over, so a raised cap takes
effect on the next call.

## Price one session by hand

```bash
PYTHONPATH=tools/budget_gate:tools/handover_telemetry \
  tools/zai_routing_audit/.venv/bin/python -m budget_gate price --session <id>
```

The command prints one USD figure. Exit 2 names the next action when
the transcript is absent or unpriceable.

## Read the results

- Exit 0 on `check`: the call allows.
- Exit 2: the call denies, with the refusal on stderr, or with a
  `decision: block` JSON object on stdout when `--json` runs.
- Any internal fault fails open, so a gate error never stops a session.

## Test and mutation run

```bash
python -m pytest tests/budget_gate/
```

The mutation run works on an out-of-tree copy that also carries
`tools/handover_telemetry` and `.claude/hooks/budget-gate.sh`, per
`tools/budget_gate/README.md`.
