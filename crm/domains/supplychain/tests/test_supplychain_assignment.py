"""The supplychain assignment's own records: the smoke run works three
cases on the stub model, the policy documents name the funnel and the
threshold, the over-limit refusal carries the limit placeholder, and the
eval set covers the assignment rules."""

import json
import subprocess
import sys
from pathlib import Path

from domains import loader

CRM_DIR = Path(__file__).resolve().parents[3]
PACK_DIR = Path(__file__).resolve().parents[1]


def the_supplychain_pack() -> loader.Pack:
    manifest = json.loads((PACK_DIR / "manifest.json").read_text())
    return loader.Pack(name="supplychain", root=PACK_DIR, manifest=manifest)


def test_the_smoke_run_works_three_cases():
    """The smoke command seeds a temporary database, works three cases on
    the stub model, and exits 0 with no network and no model key."""
    run = subprocess.run(
        [sys.executable, "smoke.py", "supplychain"],
        cwd=CRM_DIR,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    lines = [
        line for line in run.stdout.splitlines() if line.strip().startswith("ORD-")
    ]
    assert len(lines) == 3


def test_the_wording_names_the_tier_caps_and_the_expiry_rule():
    wording = " ".join((PACK_DIR / "policy" / "wording.md").read_text().split())
    assert "4,000 dollars" in wording
    assert "8,000 dollars" in wording
    assert "12,000 dollars" in wording
    assert "An expired agreement releases nothing" in wording
    assert "perishable rations" in wording
    assert "Seattle Metro, Puget Sound, Olympic Coast, and Cascade East" in wording


def test_the_manual_names_the_funnel_order_and_the_threshold():
    manual = " ".join((PACK_DIR / "policy" / "manual.md").read_text().split())
    received = manual.find("received")
    allocation = manual.find("allocation")
    pick = manual.find("pick")
    ship = manual.find("ship")
    deliver = manual.find("deliver")
    assert 0 < received < allocation < pick < ship < deliver
    assert "5,000 dollars" in manual
    assert "sign-off" in manual
    assert "backorder queue" in manual


def test_the_over_limit_refusal_carries_the_limit_placeholder():
    pack = the_supplychain_pack()
    message = pack.message("over_limit", "missing")
    assert message != "missing"
    assert "{limit}" in message
    assert "{award}" not in message
    assert "5000" not in message
    labels = pack.manifest["vocabulary"]["labels"]
    for key in ("hold.gateway_refused", "hold.over_limit"):
        assert "{award}" in labels[key], key


def test_the_eval_set_covers_the_decision_shapes():
    decisions = json.loads((PACK_DIR / "evals" / "decisions.json").read_text())
    shapes = {record["decision"] for record in decisions}
    assert {"approve", "decline", "refer"} <= shapes
    over_limit = [record for record in decisions if record["over_approval_limit"]]
    assert over_limit
    assert all(record["decision"] == "approve" for record in over_limit)
    refer = [record for record in decisions if record["decision"] == "refer"]
    assert refer
    assert all(record["award"] == 0.0 for record in refer)
    declines = [record for record in decisions if record["decision"] == "decline"]
    assert len(declines) >= 2  # the expired agreement and the goods gate
