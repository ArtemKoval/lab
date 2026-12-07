# budget_gate

A stdlib CLI and PreToolUse hook that deny model-backed dispatches when
the session spend sits at or over a cap. The Freehand plan's
host-budgets rule (item 4 of
`reports/2026-12-06-freehand-harness-analysis.md`). The gate is off by
default: while `BUDGET_GATE_CAP_USD` is unset, the hook exits 0 before
any import or pricing.

The pricing reuses `handover_telemetry`: the same price table, the same
transcript parser, no second pricer. The observed distribution from the
past unattended runs (the process-issues sessions) is $13.12 and $56.53
per run, so a cap of `30` sits between the observed runs.

## Commands

The hook shim is `.claude/hooks/budget-gate.sh`, wired under PreToolUse
for `Task|Agent|Workflow` in `.claude/settings.json`. For a human:

```bash
PYTHONPATH=tools/budget_gate:tools/handover_telemetry \
  tools/zai_routing_audit/.venv/bin/python -m budget_gate price --session <id>
# prints one USD figure, or exit 2 with the next action
```

The pricing reads the whole session transcript on every dispatch, with
the hook capped at 15 seconds. On the largest sessions the parse can
exceed the cap. The harness then treats the hook as errored and allows
the call. The gate fails open exactly where the spend is biggest.

Turn the gate on for one session:

```bash
export BUDGET_GATE_CAP_USD=30
```

## Test and mutation run

```bash
python -m pytest tests/budget_gate/
```

The mutation run works like the other gates: copy `tools/budget_gate/`,
`tests/budget_gate/`, and `pyproject.toml` into an out-of-tree directory,
and run mutmut there against the copy. Never mutate the repository.
