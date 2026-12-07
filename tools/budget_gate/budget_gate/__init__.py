"""The budget gate: a static spend ceiling for unattended agent loops.

The Freehand plan's host-budgets rule (the analysis report, item 4). The
gate is off while BUDGET_GATE_CAP_USD is unset, and prices the session
through handover-telemetry pricing when an operator turns it on.
"""
