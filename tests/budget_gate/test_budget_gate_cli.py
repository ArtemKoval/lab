"""Tests for the CLI surface: check, price, --json, the env seams.

The tests drive main() the way the shim drives it: one event on stdin,
flags on the command line, and the exit code as the verdict. The spend
seam stands in for real transcript pricing, and the streams swap in
place, which is the one patch the design accepts for a process-boundary
CLI.
"""

import io
import json
import os
import sys

from budget_gate import cli, core

EVENT = json.dumps(
    {
        "session_id": "abc-123",
        "tool_name": "Task",
        "tool_input": {"prompt": "run the loop"},
    }
)


def _run(argv, stdin_text="", cap=None, spend=None):
    names = (core.CAP_ENV, core.SPEND_ENV)
    old = {key: os.environ.get(key) for key in names}
    for key in names:
        os.environ.pop(key, None)
    if cap is not None:
        os.environ[core.CAP_ENV] = str(cap)
    if spend is not None:
        os.environ[core.SPEND_ENV] = str(spend)
    stream = io.StringIO(stdin_text)
    err = io.StringIO()
    out = io.StringIO()
    saved = sys.stdin, sys.stdout, sys.stderr
    sys.stdin, sys.stdout, sys.stderr = stream, out, err
    try:
        code = cli.main(argv, stdin=stream)
    finally:
        sys.stdin, sys.stdout, sys.stderr = saved
        for key, value in old.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return code, out.getvalue(), err.getvalue()


def test_check_is_off_without_a_cap():
    code, out, err = _run(["check"], EVENT)
    assert code == 0
    assert out == ""
    assert err == ""


def test_check_denies_at_the_cap_with_the_message():
    code, out, err = _run(["check"], EVENT, cap=30, spend=31)
    assert code == 2
    assert out == ""
    assert "budget-gate" in err
    assert "Task" in err


def test_check_allows_under_the_cap():
    code, out, err = _run(["check"], EVENT, cap=30, spend=29)
    assert code == 0


def test_check_allows_when_no_spend_evidence_exists():
    code, out, err = _run(["check"], EVENT, cap=30)
    assert code == 0


def test_check_allows_on_a_garbage_stream():
    code, out, err = _run(["check"], "{not json", cap=30, spend=999)
    assert code == 0


def test_check_json_deny_carries_the_block_decision():
    code, out, err = _run(["check", "--json"], EVENT, cap=30, spend=31)
    assert code == 2
    verdict = json.loads(out)
    assert verdict["decision"] == "block"
    assert "budget-gate" in verdict["reason"]


def test_price_needs_a_session():
    code, out, err = _run(["price"])
    assert code == 2
    assert "--session" in err


def test_price_reports_a_number_for_a_known_session(monkeypatch):
    from budget_gate import pricing_bridge

    monkeypatch.setattr(pricing_bridge, "session_cost_usd", lambda s, project_dir=None: 13.1153)
    code, out, err = _run(["price", "--session", "abc"])
    assert code == 0
    assert out.startswith("$13.1153")


def test_price_names_the_next_action_for_an_unknown_session(monkeypatch):
    from budget_gate import pricing_bridge

    monkeypatch.setattr(pricing_bridge, "session_cost_usd", lambda s, project_dir=None: None)
    code, out, err = _run(["price", "--session", "ghost"])
    assert code == 2
    assert "check the transcript exists" in err


def test_main_fails_open_when_the_run_raises(monkeypatch):
    def boom(argv=None, stdin=None):
        raise ValueError("boom")
    monkeypatch.setattr(cli, "_run", boom)
    code, out, err = _run(["check"], EVENT, cap=30, spend=999)
    assert code == 0
    assert out == ""


def test_check_allows_when_the_event_carries_no_session(monkeypatch):
    import json as json_module

    bare = json_module.dumps({"tool_name": "Task"})
    asked = []

    def no_pricing(session_id, project_dir=None):
        asked.append(session_id)
        return 999.0

    monkeypatch.setattr(cli.pricing_bridge, "session_cost_usd", no_pricing)
    code, out, err = _run(["check"], bare, cap=30)
    assert code == 0
    assert asked == []


def test_check_skips_pricing_for_a_non_string_session(monkeypatch):
    import json as json_module

    numeric = json_module.dumps({"tool_name": "Task", "session_id": 42})
    asked = []

    def no_pricing(session_id, project_dir=None):
        asked.append(session_id)
        return 999.0

    monkeypatch.setattr(cli.pricing_bridge, "session_cost_usd", no_pricing)
    code, out, err = _run(["check"], numeric, cap=30)
    assert code == 0
    assert asked == []


def test_check_denies_through_live_pricing_on_the_event_session(monkeypatch):
    """The event dict reaches the pricing bridge: the deny path runs on the
    session id the hook event carries."""
    asked = []

    def live(session_id, project_dir=None):
        asked.append(session_id)
        return 999.0

    monkeypatch.setattr(cli.pricing_bridge, "session_cost_usd", live)
    code, out, err = _run(["check"], EVENT, cap=30)
    assert code == 2
    assert asked == ["abc-123"]
    assert "budget-gate" in err


def test_check_warns_on_a_set_but_unusable_cap():
    code, out, err = _run(["check"], EVENT, cap="3O", spend=999)
    assert code == 0
    assert "stays off" in err
    assert out == ""
