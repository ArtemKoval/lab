"""The Harborline pack's protocol: the five verbs the engine calls."""

from types import SimpleNamespace

from domains.supplychain import protocol, rules


def a_case():
    return {
        "contract": SimpleNamespace(plan="standard"),
        "record": {"case_id": "ORD-2001", "items": []},
    }


CONFIG = {
    "plans": SimpleNamespace(
        plans=[
            SimpleNamespace(
                plan="standard",
                name="Harborline Standard Fulfillment",
                release_cap=4000.0,
            )
        ],
        deductible_applies_to=[],
        add_ons=[],
    ),
    "approval_limit": 5000.0,
}


def a_request(amounts):
    return SimpleNamespace(
        benefit="order",
        paid_by_others=0,
        lines=[
            SimpleNamespace(
                description="Order line",
                amount=amount,
                quantity=1,
                kind="item",
                nights=0,
                hours=0,
            )
            for amount in amounts
        ],
    )


def test_resolve_returns_the_rules_award():
    outcome = protocol.resolve(a_case(), CONFIG, a_request([1800.0, 1200.0]))
    expected = rules.work_out_award(
        a_case()["contract"], CONFIG["plans"], a_request([1800.0, 1200.0]), 5000.0
    )
    assert outcome.award == expected.award
    assert outcome.needs_sign_off == expected.needs_sign_off


def test_gate_asks_the_sign_off_question():
    assert protocol.gate({"award": 7200.0}, CONFIG) is True
    assert protocol.gate({"award": 3000.0}, CONFIG) is False


def test_execute_names_the_case_and_the_amount():
    record = protocol.execute({"record": {"case_id": "ORD-2001"}}, {"award": 3000.0})
    assert record == {"case_id": "ORD-2001", "amount": 3000.0}


def test_summarize_names_the_release():
    line = protocol.summarize({"award": 3000.0})
    assert "3,000" in line
    assert "release" in line


def test_metric_reads_the_amount():
    assert protocol.metric({"award": 3000.0}) == 3000.0
