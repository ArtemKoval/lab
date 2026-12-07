"""The CLI of the budget gate: check and price.

The `check` subcommand reads one hook event on stdin and decides. The
`price` subcommand reports one session's cost for a human. The exit
contract: 0 on allow, 2 on deny, and 0 with no output on any internal
error or when the gate is off, so a gate fault never stops a session.
The gate is off while BUDGET_GATE_CAP_USD is unset.
"""

import argparse
import json
import os
import sys

from . import core, pricing_bridge


def main(argv=None, stdin=None):
    parser = argparse.ArgumentParser(
        prog="budget_gate",
        description="Static spend gate for unattended agent loops.",
    )
    parser.add_argument("command", choices=["check", "price"])
    parser.add_argument("--json", dest="as_json", action="store_true")
    parser.add_argument(
        "--session",
        default=None,
        help="the session id for price; default: the hook event's session_id",
    )
    args = parser.parse_args(argv)
    stream = sys.stdin if stdin is None else stdin
    try:
        return _run(args, stream)
    except Exception:
        # Fail open: an unusable stream or environment allows the call.
        return 0


def _run(args, stream):
    if args.command == "price":
        return _price(args)
    return _check(args, stream)


def _price(args):
    session_id = args.session
    if not session_id:
        print(
            "budget-gate: price needs --session; pass the session id",
            file=sys.stderr,
        )
        return 2
    usd = pricing_bridge.session_cost_usd(session_id)
    if usd is None:
        print(
            "budget-gate: cannot price session "
            f"{session_id}; name one next action: check the transcript exists",
            file=sys.stderr,
        )
        return 2
    print(f"${usd:.4f}")
    return 0


def _session_spend(event):
    """Return the session spend from the seam or the live pricing."""
    forced = core.spend_from_env(dict(os.environ))
    if forced is not None:
        return forced
    session_id = (event or {}).get("session_id", "")
    if isinstance(session_id, str) and session_id:
        return pricing_bridge.session_cost_usd(session_id)
    return None


def _deny(args, tool, spend, cap):
    """Print the refusal on the surface the run selected, and return 2."""
    message = core.deny_message(tool or "the call", spend, cap)
    if args.as_json:
        print(json.dumps({"decision": "block", "reason": message}))
    else:
        print(message, file=sys.stderr)
    return 2


def _check(args, stream):
    environ = dict(os.environ)
    warning = core.cap_warning(environ)
    if warning:
        print(warning, file=sys.stderr)
    cap = core.cap_from_env(environ)
    if cap is None:
        return 0
    try:
        event = json.load(stream)
    except Exception:
        return 0
    spend = _session_spend(event)
    if spend is None:
        return 0
    if core.decide(spend, cap):
        return _deny(args, core.tool_from_event(event), spend, cap)
    return 0
