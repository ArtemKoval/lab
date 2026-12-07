"""Tests for the pricing bridge: one session's USD through the
handover-telemetry pricing, against a minimal transcript fixture."""

import json

from budget_gate import pricing_bridge


def _write_transcript(path, usage):
    path.write_text(
        json.dumps(
            {
                "type": "assistant",
                "message": {
                    "model": "glm-5.3-flash",
                    "usage": usage,
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )


def test_session_cost_prices_a_minimal_transcript(tmp_path, monkeypatch):
    _write_transcript(
        tmp_path / "sess-1.jsonl",
        {"input_tokens": 1_000_000, "output_tokens": 0},
    )
    monkeypatch.setattr(
        pricing_bridge.transcript,
        "find_named_transcript",
        lambda session_id: tmp_path / "sess-1.jsonl",
    )
    usd = pricing_bridge.session_cost_usd("sess-1")
    assert usd is not None
    assert usd > 0


def test_session_cost_returns_none_for_an_unknown_session():
    assert pricing_bridge.session_cost_usd("no-such-session-here") is None


def test_session_cost_returns_none_for_an_unreadable_file(tmp_path, monkeypatch):
    ghost = tmp_path / "ghost.jsonl"
    ghost.write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(
        pricing_bridge.transcript,
        "find_named_transcript",
        lambda session_id: ghost,
    )
    assert pricing_bridge.session_cost_usd("ghost") is None


def test_session_cost_prefers_the_project_dir_fallback(tmp_path):
    _write_transcript(
        tmp_path / "sess-2.jsonl",
        {"input_tokens": 1_000_000, "output_tokens": 0},
    )
    usd = pricing_bridge.session_cost_usd("sess-2", project_dir=tmp_path)
    assert usd is not None
    assert usd > 0


def test_session_cost_project_dir_miss_stays_none(tmp_path):
    usd = pricing_bridge.session_cost_usd("absent", project_dir=tmp_path)
    assert usd is None


def test_session_cost_returns_none_for_an_undecodable_file(tmp_path, monkeypatch):
    ghost = tmp_path / "bin.jsonl"
    ghost.write_bytes(b"\x00\xff\xfebinary")
    monkeypatch.setattr(
        pricing_bridge.transcript,
        "find_named_transcript",
        lambda session_id: ghost,
    )
    assert pricing_bridge.session_cost_usd("bin") is None


def test_session_cost_returns_none_when_pricing_raises(tmp_path, monkeypatch):
    _write_transcript(tmp_path / "raise.jsonl", {"input_tokens": 10})
    monkeypatch.setattr(
        pricing_bridge.transcript,
        "find_named_transcript",
        lambda session_id: tmp_path / "raise.jsonl",
    )

    def boom(session, table):
        raise RuntimeError("price table exploded")

    monkeypatch.setattr(pricing_bridge.metrics, "compute", boom)
    assert pricing_bridge.session_cost_usd("raise") is None
