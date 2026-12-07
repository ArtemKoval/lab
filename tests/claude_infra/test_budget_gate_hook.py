"""Pin the PreToolUse budget gate hook: settings wiring, the matcher
set, and the live deny, allow, and off paths. Mirrors
test_peak_hours_hook."""

import json
import os
import re
import stat
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / ".claude" / "hooks" / "budget-gate.sh"
SETTINGS = REPO_ROOT / ".claude" / "settings.json"
MATCHER = "Task|Agent|Workflow"

EVENT = {
    "session_id": "pin-probe",
    "tool_name": "Task",
    "tool_input": {"prompt": "run the loop"},
}


def _run_hook(event, env_extra=None):
    env = dict(os.environ)
    # A host export of the cap must not flip the pinned off verdicts.
    env.pop("BUDGET_GATE_CAP_USD", None)
    env.pop("BUDGET_GATE_SPEND_USD", None)
    env["CLAUDE_PROJECT_DIR"] = str(REPO_ROOT)
    env.update(env_extra or {})
    return subprocess.run(
        [str(SCRIPT)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
        check=False,
    )


def _hook_entry():
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    for group in settings["hooks"]["PreToolUse"]:
        if group.get("matcher") == MATCHER:
            return group["hooks"][0]
    return None


def test_script_exists_and_is_executable():
    assert SCRIPT.is_file()
    mode = os.stat(SCRIPT).st_mode
    assert mode & stat.S_IXUSR, "the hook script must carry the executable bit"


def test_settings_wire_the_gate_hook():
    entry = _hook_entry()
    assert entry is not None, "no PreToolUse group matches the gate matcher"
    assert entry["type"] == "command"
    assert entry["command"].endswith('.claude/hooks/budget-gate.sh"')
    assert "$CLAUDE_PROJECT_DIR" in entry["command"]
    assert isinstance(entry["timeout"], int) and 0 < entry["timeout"] <= 60
    assert entry.get("async") is not True


def test_settings_keep_the_prior_hooks():
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    matchers = [group.get("matcher") for group in settings["hooks"]["PreToolUse"]]
    assert "Write|Edit" in matchers, "the spec STE group must stay wired"
    peak = [
        group
        for group in settings["hooks"]["PreToolUse"]
        if "peak-hours-gate" in json.dumps(group)
    ]
    assert peak, "the peak-hours group must stay wired"


def test_matcher_covers_the_loop_entry_points():
    for name in ("Task", "Agent", "Workflow"):
        assert re.fullmatch(MATCHER, name), name


def test_matcher_excludes_the_allow_tools():
    for name in ("Read", "Write", "Edit", "Glob", "Grep", "Bash", "SendMessage"):
        assert not re.fullmatch(MATCHER, name), name


def test_the_gate_stays_off_without_a_cap():
    result = _run_hook(EVENT)
    assert result.returncode == 0
    assert result.stdout == ""


def test_a_loop_dispatch_denies_over_the_cap():
    result = _run_hook(EVENT, {"BUDGET_GATE_CAP_USD": "30", "BUDGET_GATE_SPEND_USD": "41"})
    assert result.returncode == 2
    assert "BUDGET_GATE_CAP_USD" in result.stderr


def test_a_loop_dispatch_allows_under_the_cap():
    result = _run_hook(EVENT, {"BUDGET_GATE_CAP_USD": "30", "BUDGET_GATE_SPEND_USD": "3"})
    assert result.returncode == 0
    assert result.stderr == ""
