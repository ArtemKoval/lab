"""The Harborline pack's own records: the loader, the seed models, the
eval pins, the served tools, the card words, the catalog match, and the
award consistency of the approvals."""

import json
import re
import sys
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parents[1]


def _records(name):
    return json.loads((PACK_DIR / "data" / f"{name}.json").read_text())


def _evals(name):
    return json.loads((PACK_DIR / "evals" / f"{name}.json").read_text())


def load_the_engine_loader():
    """Load the engine's pack loader by path. The copy root carries it in a
    normal run, and the working directory carries it under the mutation
    runner, whose tree mirrors the pack only."""
    import importlib.util

    for base in (Path.cwd(), *PACK_DIR.parents):
        path = base / "domains" / "loader.py"
        if path.is_file():
            spec = importlib.util.spec_from_file_location("supplychain_loader", path)
            module = importlib.util.module_from_spec(spec)
            sys.modules["supplychain_loader"] = module
            spec.loader.exec_module(module)
            return module
    raise FileNotFoundError("loader.py not found beside the pack")


def test_the_manifest_declares_the_pack():
    manifest = json.loads((PACK_DIR / "manifest.json").read_text())
    assert manifest["name"] == "supplychain"
    assert manifest["engine_api"] == 2
    assert manifest["display_name"] == "Harborline Outfitters"
    assert manifest["outcomes"] == {"release": "resolve"}
    assert manifest["effects"]["release"]["gated"] is True
    assert manifest["settings"]["award_approval_limit"] == 5000.0
    assert manifest["resolutions"] == ["approve", "decline", "refer"]
    assert manifest["documents"] == ["wording", "manual"]
    assert set(manifest["seed"]) == {
        "cases",
        "customers",
        "contracts",
        "workers",
        "company",
    }


def test_the_loader_loads_the_pack(monkeypatch):
    loader = load_the_engine_loader()
    monkeypatch.setenv("CRM_DOMAIN", "supplychain")
    pack = loader.pack()
    assert pack.name == "supplychain"
    assert pack.settings["award_approval_limit"] == 5000.0
    assert pack.load_eval is not None


def _case_defaults():
    return dict(
        customer_name="Test Customer",
        thread_id=None,
        attempts=0,
        evaluation_id=None,
        copy_of=None,
        decision=None,
        effect=None,
        sent_back_decisions=[],
        resuming=False,
    )


def test_every_seed_contract_fits_the_engine_model():
    from backend.models import Contract

    for record in _records("contracts") + _records("security/contracts"):
        assert Contract(**record).contract_id


def test_every_seed_case_fits_the_engine_model():
    from backend.models import Case

    for record in _records("cases") + _records("security/cases"):
        assert Case(**record, **_case_defaults()).case_id


def test_every_seed_customer_carries_earlier_cases_that_fit():
    from backend.models import PreviousCase

    for record in _records("customers") + _records("security/customers"):
        for earlier in record["previous_cases"]:
            assert PreviousCase(**earlier).case_id


def test_every_queued_case_has_a_pinned_decision():
    decisions = _evals("decisions")
    pinned = {record["case_id"] for record in decisions}
    queued = {record["case_id"] for record in _records("cases")}
    assert queued <= pinned


def test_every_decision_record_carries_the_seed_read_keys():
    for record in _evals("decisions"):
        seed_reads = {"case_id", "decision", "award", "tiny", "reason", "reference"}
        assert seed_reads <= set(record)


def test_no_held_out_case_names_a_queued_case():
    held_ids = {record["case_id"] for record in _evals("held_out_cases")}
    queued = {record["case_id"] for record in _records("cases")}
    queued |= {record["case_id"] for record in _records("security/cases")}
    assert held_ids.isdisjoint(queued)


def test_the_eval_set_covers_the_decision_shapes():
    by_id = {record["case_id"]: record for record in _evals("decisions")}
    assert by_id["ORD-2001"]["decision"] == "approve"
    assert by_id["ORD-2005"]["decision"] == "decline"
    assert by_id["ORD-2006"]["decision"] == "decline"
    assert by_id["ORD-2007"]["decision"] == "refer"
    assert by_id["ORD-2003"]["decision"] == "approve"
    assert by_id["ORD-2003"]["over_approval_limit"] is True
    assert by_id["ORD-2004"]["over_approval_limit"] is True
    assert all(
        record["decision"] == "approve"
        for record in _evals("decisions")
        if record["over_approval_limit"]
    )


def _catalog():
    import re

    import yaml

    reference = yaml.safe_load(
        (PACK_DIR / "context" / "reference_data.yaml").read_text()
    )
    topics = {topic["topic"]: topic for topic in reference["topics"]}
    catalog = {}
    for fact in topics["SKU catalog"]["facts"]:
        code = re.search(r"HL-[A-Z]{3}-\d{3}", fact)
        free = re.search(r"(\d+) free", fact)
        assert code and free, fact
        catalog[code.group(0)] = int(free.group(1))
    return catalog


def _tier_classes():
    import yaml

    plans_doc = yaml.safe_load((PACK_DIR / "context" / "plans.yaml").read_text())
    return {plan["plan"]: set(plan["goods_classes"]) for plan in plans_doc["plans"]}


def _sku_of(item):
    import re

    return re.search(r"HL-[A-Z]{3}-\d{3}", item["description"]).group(0)


def test_an_approval_award_matches_the_rules_value():
    """The rules reproduce every pinned approval over the stocked subset of
    the case items, derived from the catalog stock and the tier classes."""
    from types import SimpleNamespace

    from domains.supplychain import rules

    def a_tier(plan, cap):
        return SimpleNamespace(plan=plan, name=plan, release_cap=cap)

    plans = SimpleNamespace(
        plans=[
            a_tier("standard", 4000.0),
            a_tier("priority", 8000.0),
            a_tier("network", 12000.0),
        ],
        deductible_applies_to=[],
        add_ons=[],
    )
    catalog = _catalog()
    classes = _tier_classes()
    cases = {record["case_id"]: record for record in _records("cases")}
    agreements = {record["contract_id"]: record for record in _records("contracts")}
    for record in _evals("decisions"):
        if record["decision"] != "approve":
            continue
        case = cases[record["case_id"]]
        tier = classes[agreements[case["contract_id"]]["plan"]]
        stocked = [
            item
            for item in case["items"]
            if catalog[_sku_of(item)] > 0 and item["category"] in tier
        ]
        left_out = [item for item in case["items"] if item not in stocked]
        assert not left_out or record["case_id"] == "ORD-2008", (
            record["case_id"],
            left_out,
        )
        lines = [
            SimpleNamespace(description=item["description"], amount=item["amount"])
            for item in stocked
        ]
        released = -sum(
            step["amount"]
            for step in record["calculation"]
            if step["amount"] < 0 and "release cap" not in step["step"]
        )
        contract = SimpleNamespace(plan=agreements[case["contract_id"]]["plan"])
        request = SimpleNamespace(benefit="order", paid_by_others=released, lines=lines)
        award = rules.work_out_award(contract, plans, request, 5000.0)
        assert award.award == record["award"], record["case_id"]
        assert award.needs_sign_off == record["over_approval_limit"], record["case_id"]


def test_the_instructions_name_served_tools_only():
    from validate import SERVED_TOOLS

    tokens = set()
    for name in ("case.md", "queue.md", "recipe.md", "improver.md"):
        text = (PACK_DIR / "instructions" / name).read_text()
        tokens |= set(re.findall(r"`([a-z]+_[a-z_]+)`", text))
    assert tokens <= set(SERVED_TOOLS)


def test_the_examiner_raises_no_finding():
    from validate import Examiner

    findings = Examiner("supplychain").examine()
    assert [str(finding) for finding in findings] == []


def test_every_stocked_case_line_names_a_catalog_sku():
    import yaml

    reference = yaml.safe_load(
        (PACK_DIR / "context" / "reference_data.yaml").read_text()
    )
    topics = {topic["topic"]: topic for topic in reference["topics"]}
    facts = "\n".join(topics["SKU catalog"]["facts"])
    for record in _records("cases") + _records("security/cases"):
        for item in record["items"]:
            codes = re.findall(r"HL-[A-Z]{3}-\d{3}", item["description"])
            assert codes, item["description"]
            for code in codes:
                assert code in facts, (record["case_id"], code)


def test_every_stocked_case_line_sits_inside_the_tier_classes():
    import yaml

    plans_doc = yaml.safe_load((PACK_DIR / "context" / "plans.yaml").read_text())
    classes = {plan["plan"]: set(plan["goods_classes"]) for plan in plans_doc["plans"]}
    agreements = {record["contract_id"]: record for record in _records("contracts")}
    for record in _records("cases"):
        tier = classes[agreements[record["contract_id"]]["plan"]]
        for item in record["items"]:
            if (
                record["case_id"] in ("ORD-2006", "ORD-2008")
                and item["category"] not in tier
            ):
                continue  # the excluded or backordered line leaves the request
            assert item["category"] in tier, (record["case_id"], item["category"])


def test_the_agreement_card_names_no_engine_word():
    manifest = json.loads((PACK_DIR / "manifest.json").read_text())
    card = manifest["vocabulary"]["contract"]
    assert card["title"] == "Fulfillment Agreement"
    labels = [row["label"] for row in card["rows"]]
    assert labels == [
        "Agreement",
        "Tier",
        "Ship-to region",
        "Ordered on",
        "Promised delivery",
        "Order value",
        "Member since",
        "Desk",
    ]
    for word in ("plan", "add-ons", "trip", "travelers"):
        assert all(word not in label.lower() for label in labels), word


def test_the_seed_records_carry_the_pinned_counts():
    from backend.models import Worker

    workers = _records("workers")
    for record in workers:
        assert Worker(**record).worker_id
    assert len(workers) == 2
    assert sum(1 for w in workers if w["can_approve_over_limit"]) == 1
    assert len(_records("customers")) == 6
    cases = _records("cases")
    assert len(cases) == 8
    assert all(case["status"] == "waiting" for case in cases)
    tiers = {c["plan"] for c in _records("contracts")}
    assert {"standard", "priority", "network"} <= tiers
    types = {c["case_type"] for c in cases}
    assert {"release", "expedite", "backorder"} <= types


def test_the_vocabulary_carries_the_placeholders_per_surface():
    pack_manifest = json.loads((PACK_DIR / "manifest.json").read_text())
    vocabulary = pack_manifest["vocabulary"]
    assert vocabulary["award_format"] == "money"
    hold_keys = ("hold.gateway_refused", "hold.over_limit")
    for key in hold_keys:
        assert "{award}" in vocabulary["labels"][key], key
    over_limit = vocabulary["messages"]["over_limit"]
    assert "{limit}" in over_limit
    assert "{award}" not in over_limit
    assert "$" not in over_limit
    assert "5000" not in over_limit


def test_the_contract_signatures_match_the_engine_contract():
    import inspect

    from domains.supplychain import protocol, rules

    work = inspect.signature(rules.work_out_award)
    assert list(work.parameters) == ["contract", "plans", "request", "approval_limit"]
    sign_off = inspect.signature(rules.needs_sign_off)
    assert list(sign_off.parameters) == ["award", "approval_limit"]
    for name, parameters in {
        "resolve": ["case", "config", "request"],
        "gate": ["outcome", "config"],
        "execute": ["case", "outcome"],
        "summarize": ["outcome"],
        "metric": ["payload"],
    }.items():
        assert list(inspect.signature(getattr(protocol, name)).parameters) == parameters


def test_the_taught_line_builds_the_engine_models():
    from backend.models import AwardRequest, Line

    line = Line(
        description="Ridgeline 2P tent HL-RTP-214",
        amount=1800.0,
        quantity=1,
        kind="item",
        nights=0,
        hours=0,
    )
    request = AwardRequest(benefit="order", lines=[line], paid_by_others=0)
    assert request.lines[0].kind == "item"


def test_the_pack_tests_read_the_security_seed():
    assert _records("security/cases")
    assert _records("security/contracts")
    assert _records("security/customers")
