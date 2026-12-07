"""Tests for the hook shim: off by default, deny over the cap, and
allow under it. The shim runs as a subprocess the way the settings
wiring runs it, with CLAUDE_PROJECT_DIR set to the repository root."""

import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).absolute().parents[2]
SHIM = REPO_ROOT / ".claude" / "hooks" / "budget-gate.sh"

EVENT = '{"session_id": "abc-123", "tool_name": "Task"}'


def _run(env_extra):
    env = dict(os.environ)
    env.pop("BUDGET_GATE_CAP_USD", None)
    env.pop("BUDGET_GATE_SPEND_USD", None)
    env["CLAUDE_PROJECT_DIR"] = str(REPO_ROOT)
    env.update(env_extra)
    return subprocess.run(
        ["bash", str(SHIM)],
        input=EVENT,
        capture_output=True,
        text=True,
        timeout=120,
        env=env,
    )


def test_the_shim_is_off_without_a_cap():
    run = _run({})
    assert run.returncode == 0
    assert run.stdout == ""


def test_the_shim_denies_over_the_cap_with_the_seam():
    run = _run({"BUDGET_GATE_CAP_USD": "30", "BUDGET_GATE_SPEND_USD": "41"})
    assert run.returncode == 2
    assert "budget-gate" in run.stderr


def test_the_shim_allows_under_the_cap():
    run = _run({"BUDGET_GATE_CAP_USD": "30", "BUDGET_GATE_SPEND_USD": "3"})
    assert run.returncode == 0
