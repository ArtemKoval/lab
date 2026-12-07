"""Pure cap math and the deny decision for the budget gate.

No I/O lives here. The spend enters as a float, the cap as a float, and
the hook event as a dict. The functions return plain values, so tests
need no patching and the CLI stays a thin shell.
"""

CAP_ENV = "BUDGET_GATE_CAP_USD"
SPEND_ENV = "BUDGET_GATE_SPEND_USD"

_DENY_MESSAGE = (
    "budget-gate: denied {tool} — this session has spent "
    "${spend:.2f}, over the ${cap:.2f} cap. Raise {cap_env} or stop "
    "the unattended loop."
)


def cap_from_env(environ):
    """Read the cap in USD from the environment, or None when unset.

    None means the gate is off: the default state until an operator
    sets a cap from the observed spend distribution. A set but unusable
    value (garbage or negative) also reads as off; cap_warning names it.
    """
    raw = environ.get(CAP_ENV, "").strip()
    if not raw:
        return None
    try:
        value = float(raw)
    except ValueError:
        return None
    if value < 0:
        return None
    return value


def cap_warning(environ):
    """Return one stderr line when the cap env is set but unusable.

    An operator who exports a typo'd cap believes the gate is on; the
    warning keeps that state loud while the gate stays off.
    """
    raw = environ.get(CAP_ENV, "").strip()
    if not raw:
        return None
    try:
        value = float(raw)
    except ValueError:
        return f"budget-gate: {CAP_ENV}={raw!r} is not a number; the gate stays off"
    if value < 0:
        return f"budget-gate: {CAP_ENV}={raw!r} is negative; the gate stays off"
    return None


def spend_from_env(environ):
    """Read a forced spend from the environment, or None for real pricing."""
    raw = environ.get(SPEND_ENV, "").strip()
    if not raw:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def decide(spend, cap):
    """Return True when the spend is at or over the cap.

    The comparison is at-or-over: a cap of 30 stops the session at
    exactly 30 dollars spent.
    """
    if cap is None or spend is None:
        return False
    return spend >= cap


def deny_message(tool, spend, cap):
    """Build the refusal line for one denied tool call."""
    return _DENY_MESSAGE.format(tool=tool, spend=spend, cap=cap, cap_env=CAP_ENV)


def tool_from_event(event):
    """Name the tool one hook event carries, or the empty string."""
    name = (event or {}).get("tool_name", "")
    return name if isinstance(name, str) else ""
