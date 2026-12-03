"""The Harborline pack's rules: the release arithmetic and the sign-off
question, on dict-backed doubles of the engine models."""

from types import SimpleNamespace

from domains.supplychain import rules


def a_request(amounts, released=0.0):
    """One approved request of stocked order lines, whose amounts carry values."""
    return SimpleNamespace(
        benefit="order",
        paid_by_others=released,
        lines=[
            SimpleNamespace(
                description=f"Order line {index}",
                amount=amount,
                quantity=1,
                kind="item",
                nights=0,
                hours=0,
            )
            for index, amount in enumerate(amounts)
        ],
    )


def tier(plan, cap):
    return SimpleNamespace(
        plan=plan,
        name=f"Harborline {plan.title()} Fulfillment",
        release_cap=cap,
    )


PLANS = SimpleNamespace(
    plans=[
        tier("standard", 4000.0),
        tier("priority", 8000.0),
        tier("network", 12000.0),
    ],
    deductible_applies_to=[],
    add_ons=[],
)


def an_agreement(plan):
    return SimpleNamespace(plan=plan)


def steps_of(award):
    return [(entry.step, entry.amount) for entry in award.calculation]


def test_a_stocked_release_sums_the_lines():
    award = rules.work_out_award(
        an_agreement("standard"), PLANS, a_request([1800.0, 1200.0]), 5000.0
    )
    assert award.award == 3000.0
    steps = steps_of(award)
    assert any("Stocked line" in step for step, _ in steps)
    assert award.needs_sign_off is False


def test_an_order_with_prior_releases_nets_the_remainder():
    award = rules.work_out_award(
        an_agreement("standard"),
        PLANS,
        a_request([1800.0, 1200.0], released=1200.0),
        5000.0,
    )
    assert award.award == 1800.0
    steps = steps_of(award)
    assert any("already released" in step and "order" in step for step, _ in steps)


def test_a_release_past_the_cap_truncates():
    award = rules.work_out_award(
        an_agreement("priority"), PLANS, a_request([9400.0]), 5000.0
    )
    assert award.award == 8000.0
    steps = steps_of(award)
    assert any("release cap of 8000" in step for step, _ in steps)


def test_a_network_release_over_the_limit_needs_sign_off():
    award = rules.work_out_award(
        an_agreement("network"), PLANS, a_request([7200.0]), 5000.0
    )
    assert award.award == 7200.0
    assert award.needs_sign_off is True


def test_a_request_under_prior_releases_floors_at_zero():
    award = rules.work_out_award(
        an_agreement("standard"), PLANS, a_request([1200.0], released=1400.0), 5000.0
    )
    assert award.award == 0.0
    assert any("Floor at zero" in step for step, _ in steps_of(award))


def test_a_request_without_prior_releases_adds_no_subtraction_step():
    award = rules.work_out_award(
        an_agreement("network"), PLANS, a_request([300.0]), 5000.0
    )
    assert award.award == 300.0
    assert all("already released" not in step for step, _ in steps_of(award))


def test_needs_sign_off_draws_the_line_at_the_limit():
    assert rules.needs_sign_off(5000.0, 5000.0) is False
    assert rules.needs_sign_off(5000.01, 5000.0) is True
    assert rules.needs_sign_off(1800.0, 5000.0) is False
