"""Hermetic tests for the helix_lab CLI contract.

Every test reroutes the registry, the reports root, and the tool dir
into one tmp tree, so the real files stay untouched. Framework-backed
commands run against injected fakes; the real framework runs only in
the gated vendor lane.
"""

import json
import sys
import types
from pathlib import Path

import pytest

import helix_lab


class _FakeArchive:
    """The archive seam for the orchestration tests."""

    def __init__(self, champion=None):
        self.recorded = []
        self.promotions = []
        self._champion = champion

    async def live_champion(self, artifact_id):
        return self._champion

    async def record(self, variant, measurement):
        self.recorded.append((variant, measurement))

    async def promote(self, artifact_id, version, approver, reason):
        self.promotions.append((artifact_id, version, approver, reason))
        return types.SimpleNamespace(version=version)


class _FakeArtifact:
    def __init__(self, content="genesis", version=1):
        self.content = content
        self.version = version
        self.id = "prompt.helix.demo.system"

    def mutate(self, content, created_by="x", version=None):
        return _FakeArtifact(content, version or self.version + 1)


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """Reroute every lab path into one tmp tree."""
    root = tmp_path / "repo"
    tool = root / "tools" / "helix"
    tool.mkdir(parents=True)
    monkeypatch.setattr(helix_lab, "TOOL_DIR", tool)
    monkeypatch.setattr(helix_lab, "REPO_ROOT", root)
    monkeypatch.setattr(helix_lab, "REGISTRY_PATH", tool / "agents.json")
    monkeypatch.setattr(
        helix_lab, "REPORTS_ROOT", root / "reports" / "helix"
    )
    return tool


def _run(lab, argv):
    return helix_lab.main(argv)


def test_create_registers_agent_and_scaffolds_assets(lab, capsys):
    code = _run(lab, ["create", "demo", "--domain", "example"])
    assert code == 0
    registry = json.loads(helix_lab.REGISTRY_PATH.read_text())
    assert registry["demo"]["domain"] == "example"
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    assert (assets / "eval_cases.json").is_file()
    assert (assets / "genesis_prompt.txt").is_file()
    capsys.readouterr()
    _run(lab, ["create", "solo", "--domain", "d2", "--json"])
    body = json.loads(capsys.readouterr().out)
    assert body["id"] == "solo"


def test_create_duplicate_names_update(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["create", "demo", "--domain", "other"])
    assert code == 2
    assert "update demo" in capsys.readouterr().err


def test_update_appends_one_outcome_record(lab):
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, [
        "update", "demo", "--task", "ship-thing", "--outcome", "win",
        "--ref", "abc1234",
    ])
    assert code == 0
    path = helix_lab.REPORTS_ROOT / "demo" / "outcomes.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert rows[0]["outcome"] == "win"
    assert rows[0]["task"] == "ship-thing"


def test_update_unknown_agent_names_create(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, [
        "update", "ghost", "--task", "t", "--outcome", "win",
    ])
    assert code == 2
    assert "create ghost" in capsys.readouterr().err


def test_status_lists_agents_and_champion(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    capsys.readouterr()
    code = _run(lab, ["status", "--json"])
    assert code == 0
    body = json.loads(capsys.readouterr().out)
    assert body["agents"][0]["id"] == "demo"
    assert body["agents"][0]["champion_version"] is None


def test_status_reads_latest_promotion(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    agent_dir = helix_lab.REPORTS_ROOT / "demo" / "promotions"
    agent_dir.mkdir(parents=True)
    (agent_dir / "promote-1.json").write_text(json.dumps({"version": 3}))
    capsys.readouterr()
    _run(lab, ["status", "--json"])
    body = json.loads(capsys.readouterr().out)
    assert body["agents"][0]["champion_version"] == 3


def test_history_reads_records(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    _run(lab, ["update", "demo", "--task", "t", "--outcome", "loss"])
    capsys.readouterr()
    code = _run(lab, ["history", "demo", "--json"])
    assert code == 0
    body = json.loads(capsys.readouterr().out)
    assert body["outcomes"][0]["outcome"] == "loss"
    assert body["rounds"] == []


def test_history_unknown_agent_fails(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["history", "ghost"])
    assert code == 2
    assert "create ghost" in capsys.readouterr().err


def test_round_without_framework_names_setup(lab, capsys,
                                             monkeypatch, tmp_path):
    fake = tmp_path / "fakepath"
    (fake / "helix").mkdir(parents=True)
    (fake / "helix" / "__init__.py").write_text(
        "raise ImportError('simulated missing stack')\n"
    )
    monkeypatch.syspath_prepend(str(fake))
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["round", "demo"])
    assert code == 2
    assert "helix_setup.py" in capsys.readouterr().err


def test_round_without_key_refuses_live(lab, capsys, monkeypatch):
    monkeypatch.delenv("ZAI_API_KEY", raising=False)
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["round", "demo", "--live"])
    assert code == 2
    assert "ZAI_API_KEY" in capsys.readouterr().err


def _stub_framework(monkeypatch, archive, artifact):
    def fake_load():
        return (
            lambda **kw: artifact,
            lambda _path: archive,
            types.SimpleNamespace,
            types.SimpleNamespace,
            types.SimpleNamespace(PROMPT="prompt"),
        )
    monkeypatch.setattr(helix_lab, "_load_framework", fake_load)


def test_round_records_candidate_and_summary(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact("genesis"))
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [
            {"id": "q1", "question": "Why?", "keywords": ["density"]},
            {"id": "q2", "question": "How?", "keywords": ["scatter"]},
        ]
    }))
    code = _run(lab, ["round", "demo"])
    assert code == 0
    assert len(archive.recorded) == 2
    rounds_dir = helix_lab.REPORTS_ROOT / "demo" / "rounds"
    summary = json.loads(
        sorted(rounds_dir.glob("*.json"))[0].read_text()
    )
    assert summary["candidate_version"] == 2
    assert summary["wins"] == 2
    assert summary["promotable"] is True


def test_round_with_champion_uses_its_content(lab, monkeypatch):
    archive = _FakeArchive(champion=_FakeArtifact("champion text", 4))
    _stub_framework(monkeypatch, archive, _FakeArtifact("unused"))
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["round", "demo"])
    assert code == 0
    summary = json.loads(
        sorted((helix_lab.REPORTS_ROOT / "demo" / "rounds")
               .glob("*.json"))[0].read_text()
    )
    assert summary["reference_version"] == 4
    assert summary["candidate_version"] == 5


def test_scripted_judge_prefers_more_keyword_hits():
    assert helix_lab._scripted_judge(
        "density matters", "nothing here", ["density"],
    ) == "candidate"
    assert helix_lab._scripted_judge(
        "nothing here", "density matters", ["density"],
    ) == "reference"
    assert helix_lab._scripted_judge(
        "density here", "density there", ["density"],
    ) == "tie"


def test_scripted_mutate_appends_coverage_lines():
    out = helix_lab._scripted_mutate("base prompt", [
        {"id": "q1", "keywords": ["a", "b"]},
    ])
    assert out.startswith("base prompt")
    assert "- q1: a, b" in out


def test_scripted_answer_carries_head_and_question_only():
    out = helix_lab._scripted_answer("one two three four", {
        "question": "why?", "keywords": ["k1"],
    })
    assert "why?" in out
    assert "one two three four" in out
    assert "k1" not in out


class _FakeResponse:
    def __init__(self, body):
        self.choices = [types.SimpleNamespace(
            message=types.SimpleNamespace(content=body))]


def test_live_judge_maps_winner_bodies(monkeypatch):
    cases = [
        ('{"winner": "LEFT"}', "candidate"),
        ('{"winner": "RIGHT"}', "reference"),
        ('{"winner": "TIE"}', "tie"),
    ]
    for body, expected in cases:
        monkeypatch.setattr(
            helix_lab, "LIVE_COMPLETION",
            lambda **kw: _FakeResponse(body),
        )
        assert helix_lab._live_judge_pair("q", "a", "b") == expected


def test_live_judge_ties_on_malformed_body(monkeypatch):
    monkeypatch.setattr(
        helix_lab, "LIVE_COMPLETION",
        lambda **kw: _FakeResponse("not json at all"),
    )
    assert helix_lab._live_judge_pair("q", "a", "b") == "tie"


def test_promote_writes_record_and_calls_archive(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact())
    _run(lab, ["create", "demo", "--domain", "example"])
    rounds = helix_lab.REPORTS_ROOT / "demo" / "rounds"
    rounds.mkdir(parents=True)
    (rounds / "round-1.json").write_text(
        json.dumps({"candidate_version": 2})
    )
    code = _run(lab, ["promote", "demo", "2"])
    assert code == 0
    assert archive.promotions[0][1] == 2
    promotions = helix_lab.REPORTS_ROOT / "demo" / "promotions"
    body = json.loads(sorted(promotions.glob("*.json"))[0].read_text())
    assert body["version"] == 2


def test_promote_unknown_candidate_names_round(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["promote", "demo", "9"])
    assert code == 2
    assert "round demo" in capsys.readouterr().err


def test_promote_nonnumeric_candidate_fails(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    code = _run(lab, ["promote", "demo", "head"])
    assert code == 2
    assert "version number" in capsys.readouterr().err


def test_missing_registry_names_create(lab, capsys):
    code = _run(lab, ["status"])
    assert code == 2
    assert "Run create" in capsys.readouterr().err


def test_unreadable_registry_fails(lab, capsys):
    helix_lab.REGISTRY_PATH.write_text("{not json")
    code = _run(lab, ["status"])
    assert code == 2
    assert "unreadable" in capsys.readouterr().err


def test_non_object_registry_fails(lab, capsys):
    helix_lab.REGISTRY_PATH.write_text("[]")
    code = _run(lab, ["status"])
    assert code == 2
    assert "JSON object" in capsys.readouterr().err


def test_bad_outcome_word_fails(lab):
    _run(lab, ["create", "demo", "--domain", "example"])
    with pytest.raises(SystemExit) as exc:
        _run(lab, [
            "update", "demo", "--task", "t", "--outcome", "maybe",
        ])
    assert exc.value.code == 2


def test_human_lines_cover_each_command(capsys):
    assert "created" in helix_lab._human_line(
        "create", {"id": "a", "domain": "d"})
    assert "recorded" in helix_lab._human_line(
        "update", {"agent": "a", "outcome": "win"})
    assert "promotable" in helix_lab._human_line(
        "round", {"wins": 1, "losses": 0, "promotable": True})
    assert "promoted" in helix_lab._human_line(
        "promote", {"agent": "a", "version": 2})
    assert "outcomes" in helix_lab._human_line(
        "history", {"agent": "a", "outcomes": [], "rounds": [],
                    "promotions": []})
    assert "0 agents" in helix_lab._human_line("status", {"agents": []})


@pytest.fixture(autouse=True)
def _clean_helix_modules():
    """Isolate the helix* import cache around every test."""
    saved = {k: v for k, v in sys.modules.items()
             if k == "helix" or k.startswith("helix.")}
    for key in saved:
        del sys.modules[key]
    yield
    for key in [k for k in sys.modules
                if k == "helix" or k.startswith("helix.")]:
        del sys.modules[key]
    sys.modules.update(saved)


def test_assets_dir_falls_back_to_tool_tree(lab):
    entry = {}
    out = helix_lab._assets_dir(entry, "demo")
    assert out == helix_lab.TOOL_DIR / "lab_agents" / "demo"


def test_read_json_dir_skips_corrupt_files(lab, tmp_path):
    bad = tmp_path / "rounds"
    bad.mkdir()
    (bad / "a.json").write_text("{corrupt")
    (bad / "b.json").write_text('{"ok": 1}')
    assert helix_lab._read_json_dir(bad) == [{"ok": 1}]
    assert helix_lab._read_json_dir(tmp_path / "missing") == []


def test_create_keeps_preexisting_scaffolds(lab):
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    assets.mkdir(parents=True)
    (assets / "eval_cases.json").write_text('{"cases": [{"id": "q"}]}')
    (assets / "genesis_prompt.txt").write_text("custom genesis\n")
    code = _run(lab, ["create", "demo", "--domain", "example"])
    assert code == 0
    assert "custom genesis" in (
        (assets / "genesis_prompt.txt").read_text()
    )


def test_cmd_update_rejects_bad_outcome_directly(lab):
    _run(lab, ["create", "demo", "--domain", "example"])
    args = types.SimpleNamespace(
        id="demo", task="t", outcome="maybe", ref="")
    with pytest.raises(helix_lab.LabError) as exc:
        helix_lab.cmd_update(args)
    assert "outcome must be one of" in str(exc.value)


def test_load_framework_runs_the_real_import(lab, tmp_path,
                                             monkeypatch):
    fake = tmp_path / "fakelib"
    pkg = fake / "helix"
    (pkg / "archive").mkdir(parents=True)
    (pkg / "search").mkdir(parents=True)
    (pkg / "__init__.py").write_text("")
    (pkg / "artifact.py").write_text(
        "class Subtype:\n    PROMPT = 'prompt'\n\n"
        "def genesis(**kw):\n    return kw\n"
    )
    (pkg / "archive" / "__init__.py").write_text("")
    (pkg / "archive" / "sqlite_backend.py").write_text(
        "class SQLiteArchive:\n    pass\n"
    )
    (pkg / "search" / "__init__.py").write_text("")
    (pkg / "search" / "base.py").write_text(
        "class Variant:\n    pass\n"
    )
    (pkg / "signal.py").write_text(
        "class GapMeasurement:\n    pass\n"
    )
    monkeypatch.setattr(
        sys, "path", [str(fake)] + sys.path, raising=False)
    names = helix_lab._load_framework()
    assert names[1].__name__ == "SQLiteArchive"
    assert len(names) == 5


def test_load_framework_fails_on_broken_stack(lab, tmp_path,
                                              monkeypatch):
    fake = tmp_path / "fakelib"
    (fake / "helix").mkdir(parents=True)
    (fake / "helix" / "__init__.py").write_text(
        "raise ImportError('simulated missing stack')\n"
    )
    monkeypatch.setattr(
        sys, "path", [str(fake), str(helix_lab.TOOL_DIR)] + sys.path,
        raising=False)
    with pytest.raises(helix_lab.LabError) as exc:
        helix_lab._load_framework()
    assert "helix_setup.py" in str(exc.value)
    with pytest.raises(helix_lab.LabError):
        helix_lab._load_framework()


def test_round_tallies_reference_win_and_tie(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact(
        "density matters here because density rules"))
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [
            {"id": "q1", "question": "Why?", "keywords": ["density"]},
            {"id": "q2", "question": "How?", "keywords": ["scatter"]},
        ]
    }))

    def worse_mutate(_prompt, _cases):
        return "short prompt"

    monkeypatch.setattr(helix_lab, "_scripted_mutate", worse_mutate)
    code = _run(lab, ["round", "demo"])
    assert code == 0
    summary = json.loads(
        sorted((helix_lab.REPORTS_ROOT / "demo" / "rounds")
               .glob("*.json"))[0].read_text()
    )
    assert summary["losses"] >= 1


def test_round_tallies_ties_when_prompts_match(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact("same words"))
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [
            {"id": "q1", "question": "Why?", "keywords": ["words"]},
        ]
    }))
    monkeypatch.setattr(
        helix_lab, "_scripted_mutate", lambda p, _c: p)
    code = _run(lab, ["round", "demo"])
    assert code == 0
    summary = json.loads(
        sorted((helix_lab.REPORTS_ROOT / "demo" / "rounds")
               .glob("*.json"))[0].read_text()
    )
    assert summary["ties"] == 1
    assert summary["promotable"] is False


def test_round_live_route_reaches_the_live_judge(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact("base"))
    monkeypatch.setenv("ZAI_API_KEY", "synthetic-key")
    monkeypatch.setattr(
        helix_lab, "LIVE_COMPLETION",
        lambda **kw: _FakeResponse('{"winner": "LEFT"}'),
    )
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [
            {"id": "q1", "question": "Why?", "keywords": ["words"]},
        ]
    }))
    code = _run(lab, ["round", "demo", "--live"])
    assert code == 0


def test_live_judge_imports_litellm_module(monkeypatch):
    fake_litellm = types.SimpleNamespace(
        completion=lambda **kw: _FakeResponse('{"winner": "TIE"}'))
    monkeypatch.setitem(sys.modules, "litellm", fake_litellm)
    monkeypatch.setattr(helix_lab, "LIVE_COMPLETION", None)
    assert helix_lab._live_judge_pair("q", "a", "b") == "tie"


def test_live_judge_names_setup_when_litellm_missing(monkeypatch):
    monkeypatch.setitem(sys.modules, "litellm", None)
    monkeypatch.setattr(helix_lab, "LIVE_COMPLETION", None)
    with pytest.raises(helix_lab.LabError) as exc:
        helix_lab._live_judge_pair("q", "a", "b")
    assert "litellm is unavailable" in str(exc.value)


def test_history_skips_blank_and_corrupt_outcome_lines(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    outcomes = helix_lab.REPORTS_ROOT / "demo" / "outcomes.jsonl"
    outcomes.parent.mkdir(parents=True, exist_ok=True)
    outcomes.write_text(
        '\n{corrupt\n{"ts": "t", "outcome": "win", "agent": "demo",'
        ' "task": "x", "ref": ""}\n')
    capsys.readouterr()
    code = _run(lab, ["history", "demo", "--json"])
    assert code == 0
    body = json.loads(capsys.readouterr().out)
    assert len(body["outcomes"]) == 1


def test_history_without_outcomes_file_returns_empty(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    capsys.readouterr()
    code = _run(lab, ["history", "demo", "--json"])
    assert code == 0
    body = json.loads(capsys.readouterr().out)
    assert body["outcomes"] == []


def test_update_raw_record_keys_are_sorted(lab):
    _run(lab, ["create", "demo", "--domain", "example"])
    _run(lab, ["update", "demo", "--task", "t", "--outcome", "win"])
    path = helix_lab.REPORTS_ROOT / "demo" / "outcomes.jsonl"
    raw = path.read_text().splitlines()[0]
    assert raw.startswith('{"agent"')


def test_update_twice_reuses_the_records_dir(lab):
    _run(lab, ["create", "demo", "--domain", "example"])
    assert _run(lab, ["update", "demo", "--task", "a",
                      "--outcome", "win"]) == 0
    assert _run(lab, ["update", "demo", "--task", "b",
                      "--outcome", "loss"]) == 0


def test_load_framework_resolves_the_vendor_copy(lab, tmp_path,
                                                 monkeypatch):
    """The loader must prepend TOOL_DIR, so the vendor copy wins."""
    marker_pkg = helix_lab.TOOL_DIR / "helix"
    (marker_pkg / "archive").mkdir(parents=True)
    (marker_pkg / "search").mkdir(parents=True)
    (marker_pkg / "__init__.py").write_text("MARKER = 'vendor-copy'\n")
    (marker_pkg / "artifact.py").write_text(
        "class Subtype:\n    PROMPT = 'prompt'\n\n"
        "def genesis(**kw):\n    return kw\n")
    (marker_pkg / "archive" / "__init__.py").write_text("")
    (marker_pkg / "archive" / "sqlite_backend.py").write_text(
        "class SQLiteArchive:\n    pass\n")
    (marker_pkg / "search" / "__init__.py").write_text("")
    (marker_pkg / "search" / "base.py").write_text(
        "class Variant:\n    pass\n")
    (marker_pkg / "signal.py").write_text(
        "class GapMeasurement:\n    pass\n")
    fake = tmp_path / "fakelib"
    fake_pkg = fake / "helix"
    (fake_pkg / "archive").mkdir(parents=True)
    (fake_pkg / "search").mkdir(parents=True)
    (fake_pkg / "__init__.py").write_text("MARKER = 'fake'\n")
    (fake_pkg / "artifact.py").write_text(
        "class Subtype:\n    PROMPT = 'prompt'\n\n"
        "def genesis(**kw):\n    return kw\n")
    (fake_pkg / "archive" / "__init__.py").write_text("")
    (fake_pkg / "archive" / "sqlite_backend.py").write_text(
        "class SQLiteArchive:\n    pass\n")
    (fake_pkg / "search" / "__init__.py").write_text("")
    (fake_pkg / "search" / "base.py").write_text(
        "class Variant:\n    pass\n")
    (fake_pkg / "signal.py").write_text(
        "class GapMeasurement:\n    pass\n")
    monkeypatch.setattr(
        sys, "path", [str(fake)] + sys.path, raising=False)
    _genesis, archive, _variant, _gap, _subtype = (
        helix_lab._load_framework())
    import helix
    assert helix.MARKER == "vendor-copy"


def test_round_tally_mixed_computes_the_real_total(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact("base words"))
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [
            {"id": "q1", "question": "a?", "keywords": ["k1"]},
            {"id": "q2", "question": "b?", "keywords": ["k2"]},
            {"id": "q3", "question": "c?", "keywords": ["k3"]},
        ]
    }))
    verdicts = iter(["candidate", "reference", "tie"])
    monkeypatch.setattr(
        helix_lab, "_judge_pair",
        lambda *a, **k: next(verdicts),
    )
    code = _run(lab, ["round", "demo"])
    assert code == 0
    summary = json.loads(
        sorted((helix_lab.REPORTS_ROOT / "demo" / "rounds")
               .glob("*.json"))[0].read_text()
    )
    assert summary["score"] == round(1 / 3, 4)


def test_double_round_reuses_the_rounds_dir(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact("base words"))
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [{"id": "q1", "question": "a?", "keywords": ["k1"]}]
    }))
    assert _run(lab, ["round", "demo"]) == 0
    assert _run(lab, ["round", "demo"]) == 0


def test_double_promote_reuses_the_promotions_dir(lab, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact())
    _run(lab, ["create", "demo", "--domain", "example"])
    rounds = helix_lab.REPORTS_ROOT / "demo" / "rounds"
    rounds.mkdir(parents=True)
    (rounds / "round-1.json").write_text(
        json.dumps({"candidate_version": 2}))
    (rounds / "round-2.json").write_text(
        json.dumps({"candidate_version": 3}))
    assert _run(lab, ["promote", "demo", "2"]) == 0
    assert _run(lab, ["promote", "demo", "3"]) == 0


def test_status_reports_the_latest_promotion(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    agent_dir = helix_lab.REPORTS_ROOT / "demo" / "promotions"
    agent_dir.mkdir(parents=True)
    (agent_dir / "promote-1.json").write_text(json.dumps({"version": 3}))
    (agent_dir / "promote-2.json").write_text(json.dumps({"version": 9}))
    capsys.readouterr()
    _run(lab, ["status", "--json"])
    body = json.loads(capsys.readouterr().out)
    assert body["agents"][0]["champion_version"] == 9


def test_parser_requires_a_command(lab):
    with pytest.raises(SystemExit) as exc:
        helix_lab.main([])
    assert exc.value.code == 2


def test_parser_requires_command_arguments(lab):
    cases = [
        ["create", "demo"],
        ["update", "demo"],
        ["update", "demo", "--task", "t"],
        ["update", "demo", "--outcome", "win"],
    ]
    for argv in cases:
        with pytest.raises(SystemExit) as exc:
            helix_lab.main(argv)
        assert exc.value.code == 2


def test_human_output_is_not_json(lab, capsys):
    _run(lab, ["create", "demo", "--domain", "example"])
    out = capsys.readouterr().out
    assert out.startswith("created demo")
    assert '"id"' not in out


def test_round_json_output_is_sorted(lab, capsys, monkeypatch):
    archive = _FakeArchive()
    _stub_framework(monkeypatch, archive, _FakeArtifact("base words"))
    _run(lab, ["create", "demo", "--domain", "example"])
    assets = helix_lab.TOOL_DIR / "lab_agents" / "demo"
    (assets / "eval_cases.json").write_text(json.dumps({
        "cases": [{"id": "q1", "question": "a?", "keywords": ["k1"]}]
    }))
    capsys.readouterr()
    code = _run(lab, ["round", "demo", "--json"])
    assert code == 0
    raw = capsys.readouterr().out
    import json as _json
    body = _json.loads(raw)
    assert list(body) and raw.splitlines()[0].strip() == '{'
    assert '"agent"' in raw.splitlines()[1]
