"""The Harborline release rules for an approved order.

The arithmetic reads the stocked order lines from the request, subtracts
the value the desk already released against the order, floors the total at
zero, and caps it at the tier's ``release_cap``. Each step lands in the
calculation, and a release over the approval limit of 5000 dollars needs
the fulfillment lead's sign-off. The rules are pure code, with no engine
I/O.
"""

from backend.models import Award, AwardRequest, CalculationStep, Contract, Plans


def needs_sign_off(award: float, approval_limit: float) -> bool:
    """Say whether the release value needs the fulfillment lead's sign-off."""
    return award > approval_limit


def step(description: str, amount: float) -> CalculationStep:
    """Make one line of the release calculation, in dollars."""
    return CalculationStep(step=description, amount=round(amount, 2))


def line_total(request: AwardRequest) -> float:
    """Add the stocked line values up over the request lines."""
    return sum(line.amount for line in request.lines)


def sum_stocked_lines(calculation: list[CalculationStep], request: AwardRequest) -> float:
    """Record each stocked line, and return the line total."""
    total = 0.0
    for line in request.lines:
        calculation.append(step(f"Stocked line, {line.description}", line.amount))
        total += line.amount
    return total


def subtract_released(
    calculation: list[CalculationStep], total: float, released: float
) -> float:
    """Subtract the value already released against the order."""
    if released > 0:
        calculation.append(
            step("Less the value already released against the order", -released)
        )
        total -= released
    return total


def floor_at_zero(calculation: list[CalculationStep], total: float) -> float:
    """Floor the total at zero when the released value passes the lines."""
    if total < 0:
        calculation.append(step("Floor at zero, the released value passes the lines", -total))
        total = 0.0
    return total


def cap_at_release_cap(calculation: list[CalculationStep], total: float, plan) -> float:
    """Cap the total at the tier's release cap."""
    if total > plan.release_cap:
        calculation.append(
            step(
                f"Less the amount over the {plan.plan} release cap of "
                f"{plan.release_cap:g}",
                plan.release_cap - total,
            )
        )
        total = plan.release_cap
    return total


def work_out_award(
    contract: Contract, plans: Plans, request: AwardRequest, approval_limit: float
) -> Award:
    """Work out the release value of an approved order, step by step, and
    whether it needs the fulfillment lead's sign-off."""
    plan = next(plan for plan in plans.plans if plan.plan == contract.plan)
    calculation: list[CalculationStep] = []
    total = sum_stocked_lines(calculation, request)
    total = subtract_released(calculation, total, request.paid_by_others)
    total = floor_at_zero(calculation, total)
    total = cap_at_release_cap(calculation, total, plan)
    award = round(max(total, 0.0), 2)
    return Award(
        calculation=calculation,
        award=award,
        needs_sign_off=needs_sign_off(award, approval_limit),
    )
