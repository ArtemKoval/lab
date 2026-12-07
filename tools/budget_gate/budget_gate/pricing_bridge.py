"""The pricing bridge: one session's USD through handover-telemetry pricing.

The refutation fix of the Freehand plan names this reuse: the gate never
builds a second pricer. The bridge imports the handover_telemetry package
(the hook shim puts tools/handover_telemetry on the path) and reads the
same price table and transcript parser the report command runs.
"""

from pathlib import Path

from handover_telemetry import metrics, pricing, transcript


def session_cost_usd(session_id, project_dir=None):
    """Return one session's cost in USD, or None when it cannot price.

    None carries one of three states: the transcript is absent, the
    transcript carries no priced model calls, or the price table cannot
    read. The caller treats None as no evidence and allows the call.
    """
    path = transcript.find_named_transcript(session_id)
    if path is None and project_dir:
        candidate = Path(project_dir) / f"{session_id}.jsonl"
        if candidate.is_file():
            path = candidate
    if path is None:
        return None
    try:
        session = transcript.parse_session(path)
        table = pricing.load_prices()
        got = metrics.compute(session, table)
    except Exception:
        return None
    return got.cost_total
