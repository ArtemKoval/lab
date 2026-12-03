"""The Harborline pack's protocol: the five verbs the engine calls.

The engine owns the pipeline and the writes, and the pack owns what an
outcome means and what its side effect is. resolve works the release value
out through the pack's rules. gate says whether the release needs the
fulfillment lead's sign-off. execute gives the release record for an
approved order, which the engine writes, with the case reference and the
amount. summarize gives the worker-facing line, and metric gives the
number the scoring reads.
"""

from backend.models import Award, AwardRequest
from domains.supplychain import rules


def resolve(case: dict, config: dict, request: AwardRequest) -> Award:
    """Work the release value for one order out through the pack's rules."""
    return rules.work_out_award(
        contract=case["contract"],
        plans=config["plans"],
        request=request,
        approval_limit=config["approval_limit"],
    )


def gate(outcome: dict, config: dict) -> bool:
    """Say whether an outcome's release needs the fulfillment lead."""
    award, limit = outcome["award"], config["approval_limit"]
    return rules.needs_sign_off(award, limit)


def execute(case: dict, outcome: dict) -> dict:
    """Give the release record from the outcome. The engine writes it."""
    return {"case_id": case["record"]["case_id"], "amount": outcome["award"]}


def summarize(outcome: dict) -> str:
    """Give the worker-facing line for an outcome."""
    return f"order released for ${outcome['award']:,.2f}"


def metric(payload: dict) -> float:
    """Give the number the scoring reads."""
    return float(payload["award"])
