"""helix_lab: the lab-owned CLI over the vendored Helix framework.

One command drives one self-improving agent: create, update, round,
promote, status, history. The agents registry at tools/helix/agents.json
maps each agent id to its task domain and its asset directory. Records
land as JSON under reports/helix/<agent>/ and stay version-controlled.

Exit codes: 0 on success, 2 on an operational failure. A failure
message names one next action.

Usage:
    python3 tools/helix/helix_lab.py <command> ... [--json]
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOL_DIR.parent.parent
REGISTRY_PATH = TOOL_DIR / "agents.json"
REPORTS_ROOT = REPO_ROOT / "reports" / "helix"
SETUP_COMMAND = (
    "python3 tools/helix_setup/helix_setup.py --repo-root . --install"
)
OUTCOMES = ("win", "loss", "neutral")

# The live completion seam. Tests inject a fake; the live path imports
# litellm only when this is None.
LIVE_COMPLETION = None


class LabError(Exception):
    """One operational failure with one next action."""


def _fail(message):
    """Raise the one operational failure."""
    raise LabError(message)


def _now_stamp():
    """Return the UTC timestamp for record names and bodies."""
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _load_registry():
    """Return the registry dict, or fail with the create remedy."""
    if not REGISTRY_PATH.is_file():
        _fail(f"the registry is missing at {REGISTRY_PATH}. Run create.")
    try:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except ValueError as exc:
        _fail(f"the registry is unreadable: {exc}. Examine agents.json.")
    if not isinstance(data, dict):
        _fail("the registry must hold a JSON object. Examine agents.json.")
    return data


def _save_registry(data):
    """Write the registry dict back to disk."""
    REGISTRY_PATH.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def _agent_or_fail(registry, agent_id, remedy):
    """Return the agent entry or fail with the given remedy command."""
    entry = registry.get(agent_id)
    if entry is None:
        _fail(f"no agent {agent_id} in the registry. Run: helix_lab {remedy}")
    return entry


def _assets_dir(entry, agent_id):
    """Return the asset directory for one agent entry."""
    raw = entry.get("assets_dir")
    if raw:
        return REPO_ROOT / raw
    return TOOL_DIR / "lab_agents" / agent_id


def _agent_dir(agent_id):
    """Return the records directory for one agent."""
    return REPORTS_ROOT / agent_id


def _append_record(agent_id, payload):
    """Append one outcome record line to the agent outcomes file."""
    out_dir = _agent_dir(agent_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "outcomes.jsonl"
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, sort_keys=True) + "\n")


def _read_json_dir(directory):
    """Return every JSON body in a directory, sorted by name."""
    if not directory.is_dir():
        return []
    bodies = []
    for path in sorted(directory.glob("*.json")):
        try:
            bodies.append(json.loads(path.read_text(encoding="utf-8")))
        except ValueError:
            continue
    return bodies


def cmd_create(args):
    """Register one new agent and scaffold its assets."""
    if REGISTRY_PATH.is_file():
        registry = _load_registry()
    else:
        registry = {}
    if args.id in registry:
        _fail(
            f"agent {args.id} already exists. Run: helix_lab update {args.id}"
        )
    assets = TOOL_DIR / "lab_agents" / args.id
    assets.mkdir(parents=True, exist_ok=True)
    cases_path = assets / "eval_cases.json"
    if not cases_path.is_file():
        cases_path.write_text(
            json.dumps({"cases": []}, indent=2) + "\n", encoding="utf-8"
        )
    genesis_path = assets / "genesis_prompt.txt"
    if not genesis_path.is_file():
        genesis_path.write_text(
            "You are a careful assistant.\n", encoding="utf-8"
        )
    registry[args.id] = {
        "domain": args.domain,
        "assets_dir": str(assets.relative_to(REPO_ROOT)),
    }
    _save_registry(registry)
    return {"id": args.id, "domain": args.domain, "assets_dir": str(assets)}


def cmd_update(args):
    """Append one outcome record for one existing agent."""
    registry = _load_registry()
    _agent_or_fail(registry, args.id, f"create {args.id}")
    if args.outcome not in OUTCOMES:
        _fail(
            f"outcome must be one of {', '.join(OUTCOMES)}. Run update "
            "again with a listed outcome."
        )
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "agent": args.id,
        "task": args.task,
        "outcome": args.outcome,
        "ref": args.ref,
    }
    _append_record(args.id, payload)
    return payload


def _load_framework():
    """Return the upstream modules, or fail with the setup remedy."""
    if str(TOOL_DIR) not in sys.path:
        sys.path.insert(0, str(TOOL_DIR))
    try:
        from helix.artifact import Subtype, genesis
        from helix.archive.sqlite_backend import SQLiteArchive
        from helix.search.base import Variant
        from helix.signal import GapMeasurement
    except ImportError as exc:
        _fail(
            f"the framework stack is unavailable ({exc}). Run: "
            f"{SETUP_COMMAND}"
        )
    return genesis, SQLiteArchive, Variant, GapMeasurement, Subtype


def _scripted_answer(prompt, case):
    """Return the deterministic answer a prompt gives for one case.

    This is the hermetic agent seam. A live implementation replaces it
    with a model call; the round mechanics stay unchanged. The answer
    carries the prompt head only, so the judge reads what the prompt
    actually produced.
    """
    head = " ".join(prompt.split())[:200]
    return f"{head} :: {case['question']}"


def _scripted_mutate(prompt, cases):
    """Return the deterministic candidate prompt.

    This is the hermetic mutator seam. It appends one coverage line per
    case, so the candidate answers carry more rubric keywords than the
    reference. A live implementation replaces it with a model call.
    """
    lines = ["Mention every term the eval suite exercises:"]
    for case in cases:
        line = f"- {case['id']}: {', '.join(case.get('keywords', []))}"
        lines.append(line)
    return prompt.strip() + "\n\n" + "\n".join(lines)


def _scripted_judge(candidate_answer, reference_answer, keywords):
    """Return 'candidate', 'reference', or 'tie' on keyword coverage."""
    lowered = (candidate_answer or "").lower()
    reference = (reference_answer or "").lower()
    cand_hits = sum(1 for word in keywords if word.lower() in lowered)
    ref_hits = sum(1 for word in keywords if word.lower() in reference)
    if cand_hits > ref_hits:
        return "candidate"
    if ref_hits > cand_hits:
        return "reference"
    return "tie"


def _live_judge_pair(question, candidate_answer, reference_answer):
    """Return the live pairwise verdict through the z.ai endpoint."""
    completion = LIVE_COMPLETION
    if completion is None:
        try:
            import litellm
        except ImportError as exc:
            _fail(
                f"litellm is unavailable ({exc}). Run: {SETUP_COMMAND}"
            )
        completion = litellm.completion
    prompt = (
        "Compare two answers, LEFT and RIGHT, to one question.\n"
        f"Question: {question}\nAnswer LEFT: {candidate_answer}\n"
        f"Answer RIGHT: {reference_answer}\n"
        'Reply as JSON {"winner": "LEFT"|"RIGHT"|"TIE"}.'
    )
    response = completion(
        model="glm-5.3-flash",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
        max_tokens=256,
    )
    try:
        body = response.choices[0].message.content or ""
        winner = json.loads(body[body.index("{"):body.rindex("}") + 1])
        mapped = {"LEFT": "candidate", "RIGHT": "reference"}.get(
            winner.get("winner"), "tie"
        )
        return mapped
    except (ValueError, AttributeError, IndexError):
        return "tie"


def _judge_pair(live, question, cand_answer, ref_answer, keywords):
    """Route one pairwise verdict to the live or the scripted judge."""
    if live:
        return _live_judge_pair(question, cand_answer, ref_answer)
    return _scripted_judge(cand_answer, ref_answer, keywords)


def _ensure_seeded(archive, genesis, Variant, GapMeasurement, Subtype,
                   agent_id, content):
    """Seed the archive with the genesis artifact when empty.

    Return (reference artifact, artifact_id) of the current latest.
    """
    artifact_id = f"prompt.helix.{agent_id}.system"
    champion = asyncio.run(archive.live_champion(artifact_id))
    if champion is not None:
        return champion, artifact_id
    seed = genesis(
        id=artifact_id, kind=Subtype.PROMPT, content=content,
        created_by="human",
    )
    variant = Variant(artifact=seed, parent=seed, search_method="human")
    measurement = GapMeasurement(score=0.0, feedback="genesis")
    asyncio.run(archive.record(variant, measurement))
    return seed, artifact_id


def cmd_round(args):
    """Run one improvement round for one agent through the framework."""
    registry = _load_registry()
    entry = _agent_or_fail(registry, args.id, f"create {args.id}")
    if args.live and not os.environ.get("ZAI_API_KEY"):
        _fail(
            "the live lane needs ZAI_API_KEY. Set the key and run the "
            "round again."
        )
    genesis, SQLiteArchive, Variant, GapMeasurement, Subtype = (
        _load_framework()
    )
    assets = _assets_dir(entry, args.id)
    cases_doc = json.loads(
        (assets / "eval_cases.json").read_text(encoding="utf-8")
    )
    cases = cases_doc.get("cases", [])
    base_content = (
        (assets / "genesis_prompt.txt").read_text(encoding="utf-8").strip()
    )
    archive = SQLiteArchive(str(_agent_dir(args.id) / "helix_archive.sqlite"))
    ref_artifact, artifact_id = _ensure_seeded(
        archive, genesis, Variant, GapMeasurement, Subtype,
        args.id, base_content,
    )
    ref_content = ref_artifact.content
    ref_version = ref_artifact.version
    candidate_content = _scripted_mutate(ref_content, cases)
    candidate_version = ref_version + 1
    wins = losses = ties = 0
    last_feedback = ""
    for case in cases:
        keywords = case.get("keywords", [])
        cand_answer = _scripted_answer(candidate_content, case)
        ref_answer = _scripted_answer(ref_content, case)
        verdict = _judge_pair(
            args.live, case["question"], cand_answer, ref_answer, keywords
        )
        if verdict == "candidate":
            wins += 1
            last_feedback = f"candidate covered more of {case['id']}"
        elif verdict == "reference":
            losses += 1
        else:
            ties += 1
    total = max(wins + losses + ties, 1)
    score = wins / total
    candidate = ref_artifact.mutate(
        candidate_content, created_by="helix_lab_round",
        version=candidate_version,
    )
    variant = Variant(
        artifact=candidate,
        parent=ref_artifact,
        search_method="helix_lab_spo",
    )
    measurement = GapMeasurement(
        score=score, feedback=last_feedback or "no decisive cases",
    )
    asyncio.run(archive.record(variant, measurement))
    summary = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "agent": args.id,
        "artifact_id": artifact_id,
        "reference_version": ref_version,
        "candidate_version": candidate_version,
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "score": round(score, 4),
        "promotable": wins > losses,
        "live": bool(args.live),
    }
    rounds_dir = _agent_dir(args.id) / "rounds"
    rounds_dir.mkdir(parents=True, exist_ok=True)
    stamp = _now_stamp()
    (rounds_dir / f"round-{stamp}.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return summary


def cmd_promote(args):
    """Record one promotion for one named candidate version."""
    registry = _load_registry()
    _agent_or_fail(registry, args.id, f"create {args.id}")
    rounds = _read_json_dir(_agent_dir(args.id) / "rounds")
    known = {body.get("candidate_version") for body in rounds}
    try:
        version = int(args.candidate)
    except ValueError:
        _fail(
            f"candidate must be a version number. Run history {args.id} "
            "to see the recorded rounds."
        )
    if version not in known:
        _fail(
            f"no recorded round holds candidate version {version}. Run "
            f"round {args.id} first."
        )
    _genesis, SQLiteArchive, _Variant, _Gap, _Subtype = _load_framework()
    archive = SQLiteArchive(str(_agent_dir(args.id) / "helix_archive.sqlite"))
    artifact_id = f"prompt.helix.{args.id}.system"
    record = asyncio.run(archive.promote(
        artifact_id, version, approver="operator",
        reason="helix_lab promote",
    ))
    body = {
        "ts": _now_stamp(),
        "agent": args.id,
        "artifact_id": artifact_id,
        "version": version,
        "approver": "operator",
        "reason": "helix_lab promote",
    }
    promotions_dir = _agent_dir(args.id) / "promotions"
    promotions_dir.mkdir(exist_ok=True)
    (promotions_dir / f"promote-{body['ts']}.json").write_text(
        json.dumps(body, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return {
        "agent": args.id,
        "version": version,
        "archive_version": getattr(record, "version", version),
    }


def cmd_status(_args):
    """Report every agent with its domain and its latest promotion."""
    registry = _load_registry()
    rows = []
    for agent_id, entry in sorted(registry.items()):
        promotions = _read_json_dir(_agent_dir(agent_id) / "promotions")
        latest = promotions[-1] if promotions else None
        rows.append({
            "id": agent_id,
            "domain": entry.get("domain"),
            "champion_version": latest.get("version") if latest else None,
        })
    return {"agents": rows}


def cmd_history(args):
    """Read the outcome records and the round and promotion lists."""
    registry = _load_registry()
    _agent_or_fail(registry, args.id, f"create {args.id}")
    agent_dir = _agent_dir(args.id)
    outcomes = []
    outcomes_path = agent_dir / "outcomes.jsonl"
    if outcomes_path.is_file():
        for line in outcomes_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    outcomes.append(json.loads(line))
                except ValueError:
                    continue
    return {
        "agent": args.id,
        "outcomes": outcomes,
        "rounds": _read_json_dir(agent_dir / "rounds"),
        "promotions": _read_json_dir(agent_dir / "promotions"),
    }


def _human_line(command, result):
    """Return the one-line human summary for a command result."""
    if command == "create":
        return f"created {result['id']} for domain {result['domain']}"
    if command == "update":
        return f"recorded {result['outcome']} for {result['agent']}"
    if command == "round":
        return (
            f"round done: {result['wins']} wins, {result['losses']} "
            f"losses, promotable={result['promotable']}"
        )
    if command == "promote":
        return f"promoted {result['agent']} to version {result['version']}"
    if command == "history":
        return (
            f"{result['agent']}: {len(result['outcomes'])} outcomes, "
            f"{len(result['rounds'])} rounds, "
            f"{len(result['promotions'])} promotions"
        )
    rows = result.get("agents", [])
    return f"{len(rows)} agents registered"


def build_parser():
    """Return the argument parser with one subparser per command."""
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true",
                        dest="as_json", default=False)
    parser = argparse.ArgumentParser(
        description="Drive one self-improving agent per command.",
        parents=[common],
    )
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", parents=[common],
                            help="register a new agent")
    create.add_argument("id")
    create.add_argument("--domain", required=True)
    create.set_defaults(func=cmd_create)

    update = sub.add_parser("update", parents=[common],
                            help="append one outcome record")
    update.add_argument("id")
    update.add_argument("--task", required=True)
    update.add_argument("--outcome", required=True, choices=OUTCOMES)
    update.add_argument("--ref", default="")
    update.set_defaults(func=cmd_update)

    round_p = sub.add_parser("round", parents=[common],
                             help="run one improvement round")
    round_p.add_argument("id")
    round_p.add_argument("--live", action="store_true")
    round_p.set_defaults(func=cmd_round)

    promote = sub.add_parser("promote", parents=[common],
                             help="record one promotion")
    promote.add_argument("id")
    promote.add_argument("candidate")
    promote.set_defaults(func=cmd_promote)

    status = sub.add_parser("status", parents=[common],
                            help="list agents and champions")
    status.set_defaults(func=cmd_status)

    history = sub.add_parser("history", parents=[common],
                             help="read the agent records")
    history.add_argument("id")
    history.set_defaults(func=cmd_history)
    return parser


def main(argv=None):
    """Run one command and translate the failure contract."""
    args = build_parser().parse_args(argv)
    try:
        result = args.func(args)
    except LabError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(_human_line(args.command, result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
