#!/usr/bin/env python3
"""Probe the z.ai coding plan gateway effort handling for glm-5.3-flash.

The probe sends one fixed, small request per harness effort level through
the same endpoint Claude Code uses, with the request shape Claude Code
sends. It records what the gateway accepts, what the model returns, and
what the credit pools do. Without --execute it prints the plan and sends
nothing.

Run:

    python3 probe_effort.py            # plan to stdout, sends nothing
    python3 probe_effort.py --execute  # sends the requests, writes --output

Exit code 0 means the probe ran. Exit code 2 means an operational
failure. The auth token never prints.
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_SETTINGS = Path.home() / ".claude" / "settings.json"
QUOTA_PATH = "/api/monitor/usage/quota/limit"
MODEL = "glm-5.3-flash"
DEFAULT_MAX_TOKENS = 1024
PROMPT = (
    "How many ordered pairs of positive integers (a, b) satisfy a*b=36? "
    "List every pair, then give the sum of a+b over all pairs. "
    "Reason carefully step by step, then answer."
)

# The request shape mirrors the transcript evidence of a Claude Code
# request on 2026-12-21: effort rides in output_config, thinking is
# adaptive, and the beta list carries the effort capability.
BETAS = [
    "context-management-2025-06-27",
    "thinking-token-count-2026-05-13",
    "advanced-tool-use-2025-11-20",
    "effort-2025-11-24",
    "thinking-display-updates-2026-08-18",
]

# One case per harness level, one no-effort control, one level the
# coding plan maps, one value nothing supports, and one thinking
# disable check against its adaptive baseline.
CASES = [
    {"label": "control-no-effort", "effort": None},
    {"label": "low", "effort": "low"},
    {"label": "medium", "effort": "medium"},
    {"label": "high", "effort": "high"},
    {"label": "xhigh", "effort": "xhigh"},
    {"label": "max", "effort": "max"},
    {"label": "minimal", "effort": "minimal"},
    {"label": "invalid-turbo", "effort": "turbo"},
    {
        "label": "thinking-disabled",
        "effort": "low",
        "thinking": {"type": "disabled"},
    },
]


def redact(secret):
    """Return a placeholder that carries no part of the secret value."""
    if not secret:
        return ""
    return "[redacted]"


def sanitize(text, token):
    """Remove a secret value from free text."""
    if token and token in text:
        return text.replace(token, redact(token))
    return text


def tolerant_json(text):
    """Parse JSON, then retry with the control-character-tolerant parser."""
    try:
        return json.loads(text)
    except ValueError:
        pass
    try:
        return json.loads(text, strict=False)
    except ValueError as exc:
        raise ValueError(f"unparsable JSON: {exc}") from exc


def load_settings(path):
    """Read the settings file and return (base_url, token)."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    env = data.get("env") or {}
    base_url = env.get("ANTHROPIC_BASE_URL")
    token = env.get("ANTHROPIC_AUTH_TOKEN") or ""
    if not base_url:
        raise ValueError(f"no ANTHROPIC_BASE_URL in {path}")
    if not token:
        raise ValueError(f"no ANTHROPIC_AUTH_TOKEN in {path}")
    return base_url.rstrip("/"), token


def console_base(base_url):
    """Derive the console origin from a model API base URL."""
    parts = urlsplit(base_url)
    if not parts.scheme or not parts.netloc:
        raise ValueError(f"not a usable base URL: {base_url}")
    return f"{parts.scheme}://{parts.netloc}"


def build_payload(effort, max_tokens, thinking=None):
    """Build one request body in the Claude Code wire shape."""
    payload = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": PROMPT}],
        "betas": list(BETAS),
        "thinking": thinking or {"type": "adaptive", "display": "updates"},
        "context_management": {
            "edits": [{"type": "clear_thinking_20251015", "keep": "all"}]
        },
    }
    if effort is not None:
        payload["output_config"] = {"effort": effort}
    return payload


class TransportError(Exception):
    """A request to an endpoint failed."""


class Transport:
    """HTTP transport for the model API and the console endpoint."""

    def __init__(self, base_url, token, timeout=120.0):
        self.base_url = base_url
        self.token = token
        self.timeout = timeout

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.token}",
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
            "Accept": "application/json",
        }

    def _excerpt(self, exc):
        """Return a redacted 200 character excerpt of an error body."""
        body = exc.read().decode("utf-8", "replace")[:200]
        return sanitize(body, self.token)

    def post_json(self, url, payload):
        """Send a JSON POST request and return (parsed_body, latency_seconds)."""
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url, data=data, headers=self._headers(), method="POST"
        )
        start = time.monotonic()
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = tolerant_json(response.read().decode("utf-8", "replace"))
            return body, round(time.monotonic() - start, 3)
        except urllib.error.HTTPError as exc:
            raise TransportError(f"HTTP {exc.code}: {self._excerpt(exc)}") from exc
        except urllib.error.URLError as exc:
            raise TransportError(f"connection failed: {exc.reason}") from exc
        except OSError as exc:
            raise TransportError(f"request failed: {exc}") from exc

    def get_json(self, url):
        """Send a JSON GET request and return the parsed body."""
        request = urllib.request.Request(url, headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return tolerant_json(response.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as exc:
            raise TransportError(f"HTTP {exc.code}: {self._excerpt(exc)}") from exc
        except (urllib.error.URLError, OSError) as exc:
            raise TransportError(f"request failed: {exc}") from exc


def parse_quota(payload):
    """Normalize the credit pool state. Accepts both known envelopes."""
    data = payload.get("data") if isinstance(payload, dict) else None
    limits = data.get("limits") if isinstance(data, dict) else None
    if not isinstance(limits, list):
        limits = payload.get("limits") if isinstance(payload, dict) else None
    if not isinstance(limits, list):
        raise ValueError("unexpected quota shape")
    return [
        {
            "type": limit.get("type"),
            "consumed": limit.get("currentValue"),
            "remaining": limit.get("remaining"),
        }
        for limit in limits
        if isinstance(limit, dict)
    ]


def pool_deltas(before, after):
    """Pair two pool snapshots by position and compute the consumed delta."""
    deltas = []
    for index, pool in enumerate(after):
        previous = before[index]["consumed"] if index < len(before) else None
        current = pool["consumed"]
        complete = previous is not None and current is not None
        delta = current - previous if complete else None
        deltas.append({"type": pool["type"], "delta": delta})
    return deltas


def thinking_stats(content):
    """Count thinking blocks and their text length in one response."""
    blocks = content if isinstance(content, list) else []
    thinking_blocks = [
        block
        for block in blocks
        if isinstance(block, dict) and block.get("type") == "thinking"
    ]
    total = 0
    for block in thinking_blocks:
        body = block.get("thinking") or block.get("text") or ""
        if isinstance(body, str):
            total += len(body)
    return {"thinking_blocks": len(thinking_blocks), "thinking_chars": total}


def utc_now():
    """Return the current UTC time as one ISO string."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def plan(cases, max_tokens, repeat):
    """Return the run plan without sending anything."""
    return {
        "spend": False,
        "captured_at": utc_now(),
        "model": MODEL,
        "max_tokens": max_tokens,
        "repeat": repeat,
        "cases": [case["label"] for case in cases],
        "requests": len(cases) * repeat,
        "quota_reads": len(cases) * repeat + 1,
        "note": "each case sends one request, sleeps 2s, then reads the pools once",
    }


def select_cases(levels):
    """Return the cases whose labels the levels filter names. None keeps all."""
    if not levels:
        return list(CASES)
    wanted = {name.strip() for name in levels.split(",") if name.strip()}
    return [case for case in CASES if case["label"] in wanted]


def execute(
    transport, base_url, token, cases, max_tokens, repeat, sleep=time.sleep,
    sleep_seconds=2.0,
):
    """Run every case the given number of rounds and return one row per run.

    The rounds interleave: each round runs the whole case list, so time
    drift hits every level once per round.
    """
    origin = console_base(base_url)
    messages_url = base_url + "/v1/messages"
    quota_endpoint = origin + QUOTA_PATH
    rows = []
    before = parse_quota(transport.get_json(quota_endpoint))
    for round_index in range(repeat):
        for case in cases:
            payload = build_payload(case["effort"], max_tokens, case.get("thinking"))
            row = {
                "label": case["label"],
                "effort_sent": case["effort"],
                "run": round_index + 1,
            }
            latency = None
            try:
                response, latency = transport.post_json(messages_url, payload)
                if not isinstance(response, dict):
                    raise ValueError("unexpected messages shape")
                row.update(
                    {
                        "status": "ok",
                        "echoed_model": response.get("model"),
                        "stop_reason": response.get("stop_reason"),
                        "latency_seconds": latency,
                        "usage": response.get("usage") or {},
                        "thinking": thinking_stats(response.get("content")),
                        "error": None,
                    }
                )
            except (TransportError, ValueError) as exc:
                row.update(
                    {
                        "status": "error",
                        "latency_seconds": latency,
                        "error": sanitize(str(exc), token),
                    }
                )
            sleep(sleep_seconds)
            after = parse_quota(transport.get_json(quota_endpoint))
            row["pools"] = pool_deltas(before, after)
            before = after
            rows.append(row)
    return {
        "spend": True,
        "captured_at": utc_now(),
        "model": MODEL,
        "max_tokens": max_tokens,
        "repeat": repeat,
        "cases": rows,
    }


def print_table(data):
    """Print a compact result table for the console."""
    if not data.get("spend"):
        print(json.dumps(data, indent=2))
        return
    print(
        f"{'case':<18} {'status':<7} {'s':>6} {'in':>6} {'out':>6} "
        f"{'think':>5} {'pool deltas':<30}"
    )
    for row in data["cases"]:
        usage = row.get("usage") or {}
        thinking = row.get("thinking") or {}
        deltas = ", ".join(
            f"{pool.get('type')}:{pool.get('delta')}" for pool in row.get("pools") or []
        )
        latency = row.get("latency_seconds")
        print(
            f"{row['label']:<18} {row.get('status', '?'):<7} "
            f"{latency if latency is not None else 0:>6} "
            f"{usage.get('input_tokens') or 0:>6} "
            f"{usage.get('output_tokens') or 0:>6} "
            f"{thinking.get('thinking_blocks') or 0:>5} "
            f"{deltas:<30}"
        )
        if row.get("error"):
            print(f"  error: {row['error']}")


def main(argv=None):
    """Parse arguments and run the probe."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--execute", action="store_true", help="send the requests")
    parser.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS)
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    parser.add_argument(
        "--levels", default="",
        help="comma-separated case labels; the default runs every case",
    )
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).parent / "results.json"
    )
    args = parser.parse_args(argv)
    cases = select_cases(args.levels)
    if not cases:
        print(f"no case matches the levels filter: {args.levels}")
        print(
            "next action: pass labels from this list: "
            + ", ".join(case["label"] for case in CASES)
        )
        return 2
    if not args.execute:
        # The plan carries no evidence, so it never overwrites an output
        # file that holds results.
        print(json.dumps(plan(cases, args.max_tokens, args.repeat), indent=2))
        return 0
    token = ""
    try:
        base_url, token = load_settings(args.settings)
        transport = Transport(base_url, token)
        data = execute(transport, base_url, token, cases, args.max_tokens, args.repeat)
    except (OSError, ValueError, TransportError) as exc:
        print(f"probe failed: {sanitize(str(exc), token)}")
        print("next action: run the plan form without --execute to inspect the setup")
        return 2
    args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print_table(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
