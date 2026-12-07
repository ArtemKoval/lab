#!/bin/bash
# budget-gate hook shim.
# Reads one PreToolUse event on standard input and decides it through
# the budget_gate CLI. Exit 2 blocks the call when the session spend
# sits at or over the configured cap. Exit 0 allows. The gate is off
# while BUDGET_GATE_CAP_USD is unset, and a missing root, a missing
# interpreter, or a gate fault exits 0 with no output, so a gate fault
# never stops a session.
# See reports/2026-12-06-freehand-harness-analysis.md, ranked item 4.

set -u

# Repo root: CLAUDE_PROJECT_DIR when it names the package, else derive
# from $0 (script at <root>/.claude/hooks/), else empty.
ROOT=""
if [ -n "${CLAUDE_PROJECT_DIR:-}" ] && [ -d "$CLAUDE_PROJECT_DIR/tools/budget_gate" ]; then
  ROOT="$CLAUDE_PROJECT_DIR"
else
  case "$0" in
    */*|*\\*) SCRIPT_DIR="$(cd "${0%[/\\]*}" 2>/dev/null && pwd)" ;;
    *) SCRIPT_DIR="$(pwd)" ;;
  esac
  if [ -n "$SCRIPT_DIR" ] && [ -d "$SCRIPT_DIR/../../tools/budget_gate" ]; then
    ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
  fi
fi

if [ -z "$ROOT" ]; then
  exit 0
fi

# The gate is off without a cap; exit before any import or pricing.
if [ -z "${BUDGET_GATE_CAP_USD:-}" ]; then
  exit 0
fi

# Shared venv interpreter first, system python3 as the fallback.
PY="$ROOT/tools/zai_routing_audit/.venv/bin/python"
if [ ! -x "$PY" ]; then
  PY="$(command -v python3 || true)"
fi
if [ -z "$PY" ]; then
  exit 0
fi

PYTHONPATH="$ROOT/tools/budget_gate:$ROOT/tools/handover_telemetry" "$PY" -m budget_gate check
exit $?
