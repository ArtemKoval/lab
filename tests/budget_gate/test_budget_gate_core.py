"""Tests for the pure cap math of the budget gate."""

from budget_gate import core


def test_cap_from_env_reads_a_cap():
    assert core.cap_from_env({"BUDGET_GATE_CAP_USD": "30"}) == 30.0


def test_cap_from_env_is_off_when_unset_or_blank():
    assert core.cap_from_env({}) is None
    assert core.cap_from_env({"BUDGET_GATE_CAP_USD": "  "}) is None


def test_cap_from_env_rejects_garbage_and_negatives():
    assert core.cap_from_env({"BUDGET_GATE_CAP_USD": "rich"}) is None
    assert core.cap_from_env({"BUDGET_GATE_CAP_USD": "-5"}) is None


def test_spend_from_env_reads_a_forced_spend():
    assert core.spend_from_env({"BUDGET_GATE_SPEND_USD": "41.5"}) == 41.5
    assert core.spend_from_env({}) is None
    assert core.spend_from_env({"BUDGET_GATE_SPEND_USD": "nope"}) is None


def test_decide_stops_at_and_over_the_cap():
    assert core.decide(30.0, 30.0) is True
    assert core.decide(31.0, 30.0) is True


def test_decide_allows_under_an_on_cap():
    assert core.decide(29.99, 30.0) is False


def test_decide_allows_when_the_gate_is_off_or_blind():
    assert core.decide(999.0, None) is False
    assert core.decide(None, 30.0) is False


def test_deny_message_names_the_tool_the_spend_and_the_escape():
    message = core.deny_message("Task", 41.5, 30.0)
    assert "Task" in message
    assert "$41.50" in message
    assert "$30.00" in message
    assert core.CAP_ENV in message


def test_tool_from_event_reads_the_name_and_tolerates_junk():
    assert core.tool_from_event({"tool_name": "Task"}) == "Task"
    assert core.tool_from_event({"tool_name": 42}) == ""
    assert core.tool_from_event(None) == ""


def test_cap_from_env_accepts_zero_and_sub_one_caps():
    """A zero cap denies everything and stays on; a sub-one cap prices
    fine. Both pins separate the boundary mutants of the guard."""
    assert core.cap_from_env({"BUDGET_GATE_CAP_USD": "0"}) == 0.0
    assert core.cap_from_env({"BUDGET_GATE_CAP_USD": "0.5"}) == 0.5


def test_cap_warning_names_a_set_but_unusable_cap():
    assert core.cap_warning({"BUDGET_GATE_CAP_USD": "3O"}) is not None
    assert core.cap_warning({"BUDGET_GATE_CAP_USD": "-5"}) is not None
    assert core.cap_warning({"BUDGET_GATE_CAP_USD": "30"}) is None
    assert core.cap_warning({}) is None


def test_cap_warning_stays_quiet_on_zero_and_sub_one_caps():
    """A zero cap denies everything and stays on; a sub-one cap prices
    fine. Both pins separate the boundary mutants of the guard."""
    assert core.cap_warning({"BUDGET_GATE_CAP_USD": "0"}) is None
    assert core.cap_warning({"BUDGET_GATE_CAP_USD": "0.5"}) is None

