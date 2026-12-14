"""Hermetic tests for the helix setup doctor contract."""

import json
import subprocess
import sys
import types
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).absolute().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tools" / "helix_setup"))

import helix_setup  # noqa: E402


@pytest.fixture
def vendor(tmp_path):
    """Build the minimal vendor tree in one tmp root."""
    root = tmp_path / "repo"
    base = root / "tools" / "helix"
    base.mkdir(parents=True)
    for name in helix_setup.COPIES:
        (base / name).mkdir()
    (base / "VENDOR.md").write_text(
        f"pin {helix_setup.PIN} and the provenance\n"
    )
    (base / "requirements.txt").write_text("pydantic\n")
    return root


def _run_doctor(root, argv):
    return helix_setup.main(["--repo-root", str(root)] + argv)


def test_missing_base_reports_the_copy_step(tmp_path, capsys):
    code = _run_doctor(tmp_path, [])
    assert code == 2
    out = capsys.readouterr().out
    assert "vendor copy step" in out


def test_wired_tree_passes_with_venv_absent(vendor, capsys):
    code = _run_doctor(vendor, [])
    assert code == 2
    out = capsys.readouterr().out
    assert "the venv is missing" in out


def test_json_report_carries_ok_and_status(vendor, capsys):
    _run_doctor(vendor, ["--json"])
    body = json.loads(capsys.readouterr().out)
    assert body["ok"] is False
    assert body["status"]["venv"] == "absent"
    assert body["status"]["copies"] == "present"


def test_broken_provenance_names_the_restore(vendor, capsys):
    base = vendor / "tools" / "helix"
    (base / "VENDOR.md").write_text("no pin here\n")
    code = _run_doctor(vendor, [])
    assert code == 2
    assert "VENDOR.md" in capsys.readouterr().out


def test_missing_requirements_names_the_restore(vendor, capsys):
    base = vendor / "tools" / "helix"
    (base / "requirements.txt").unlink()
    code = _run_doctor(vendor, [])
    assert code == 2
    assert "requirements.txt is missing" in capsys.readouterr().out


def test_missing_copy_names_the_copy(vendor, capsys):
    base = vendor / "tools" / "helix"
    (base / "agents").rmdir()
    code = _run_doctor(vendor, [])
    assert code == 2
    assert "agents/" in capsys.readouterr().out


def test_good_import_reports_ok(vendor, capsys):
    base = vendor / "tools" / "helix"
    venv_bin = base / ".venv" / "bin"
    venv_bin.mkdir(parents=True)
    (venv_bin / "python").write_text("#!/bin/sh\nexit 0\n")
    (venv_bin / "python").chmod(0o755)
    assert helix_setup._check_import(base) is True
    code = _run_doctor(vendor, [])
    assert code == 0
    assert "complete" in capsys.readouterr().out


def test_broken_import_names_the_repair(vendor, capsys, monkeypatch):
    base = vendor / "tools" / "helix"
    venv_bin = base / ".venv" / "bin"
    venv_bin.mkdir(parents=True)
    (venv_bin / "python").write_text("#!/bin/sh\nexit 0\n")
    (venv_bin / "python").chmod(0o755)
    monkeypatch.setattr(
        helix_setup, "_check_import", lambda _base: False
    )
    code = _run_doctor(vendor, [])
    assert code == 2
    assert "--install to repair" in capsys.readouterr().out


def test_install_skips_a_healthy_venv(vendor, monkeypatch):
    calls = []

    def fake_examine(root):
        return [], {
            "copies": "present", "provenance": "present",
            "requirements": "present", "venv": "present",
            "import": "ok",
        }

    monkeypatch.setattr(helix_setup, "examine", fake_examine)

    def fail_run(*_a, **_k):
        calls.append("ran")
        raise AssertionError("install must not run commands")

    monkeypatch.setattr(subprocess, "run", fail_run)
    problems, status = helix_setup.install(vendor)
    assert problems == []
    assert status["venv"] == "present"
    assert calls == []


def test_install_builds_venv_and_reexamines(vendor, monkeypatch):
    commands = []
    states = iter([
        (["venv missing"], {"venv": "absent", "import": "unavailable"}),
        ([], {"venv": "present", "import": "ok"}),
    ])

    def fake_examine(_root):
        return next(states)

    def fake_run(cmd, **_k):
        commands.append(cmd[0:2])
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(helix_setup, "examine", fake_examine)
    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    problems, status = helix_setup.install(vendor)
    assert problems == []
    assert status["import"] == "ok"
    assert len(commands) == 2


def test_install_reports_venv_build_failure(vendor, monkeypatch):
    monkeypatch.setattr(helix_setup, "examine", lambda root: (
        ["the venv is missing. Run with --install to build it."], {
            "copies": "present", "provenance": "present",
            "requirements": "present", "venv": "absent",
            "import": "unavailable",
        }))

    def fake_run(cmd, **_k):
        return types.SimpleNamespace(
            returncode=1, stdout="", stderr="disk full")

    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    problems, status = helix_setup.install(vendor)
    assert status["venv"] == "absent"
    assert any("venv build failed" in p for p in problems)


def test_install_reports_pip_failure(vendor, monkeypatch):
    seen = []

    def fake_run(cmd, **_k):
        seen.append(str(cmd[0]))
        if seen[-1].endswith("pip"):
            return types.SimpleNamespace(
                returncode=1, stdout="", stderr="no wheels")
        return types.SimpleNamespace(
            returncode=0, stdout="", stderr="")

    monkeypatch.setattr(helix_setup, "examine", lambda root: (
        [], {
            "copies": "present", "provenance": "present",
            "requirements": "present", "venv": "absent",
            "import": "unavailable",
        }))
    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    problems, _status = helix_setup.install(vendor)
    assert any("pip install failed" in p for p in problems)


def test_install_reexamines_after_success(vendor, monkeypatch):
    states = iter([
        (["venv missing"], {"venv": "absent", "import": "unavailable"}),
        ([], {"venv": "present", "import": "ok"}),
    ])

    def fake_examine(_root):
        return next(states)

    def fake_run(cmd, **_k):
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(helix_setup, "examine", fake_examine)
    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    problems, status = helix_setup.install(vendor)
    assert problems == []
    assert status["venv"] == "present"


def test_install_dispatch_reaches_install(vendor, monkeypatch, capsys):
    monkeypatch.setattr(helix_setup, "examine", lambda root: (
        [], {
            "copies": "present", "provenance": "present",
            "requirements": "present", "venv": "present",
            "import": "ok",
        }))
    code = helix_setup.main([
        "--repo-root", str(vendor), "--install", "--json"])
    assert code == 0
    body = json.loads(capsys.readouterr().out)
    assert body["ok"] is True


def test_install_reexamines_on_broken_import(vendor, monkeypatch):
    calls = []

    def counting_examine(_root):
        calls.append(1)
        return ["repair needed"], {
            "copies": "present", "provenance": "present",
            "requirements": "present", "venv": "present",
            "import": "broken",
        }

    def fake_run(_cmd, **_k):
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(helix_setup, "examine", counting_examine)
    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    helix_setup.install(vendor)
    assert len(calls) == 2


def test_install_pip_call_captures_output(vendor, monkeypatch):
    recorded = []

    def fake_run(cmd, **kwargs):
        recorded.append((list(cmd), kwargs))
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    states = iter([
        (["venv missing"], {"venv": "absent", "import": "unavailable"}),
        ([], {"venv": "present", "import": "ok"}),
    ])
    monkeypatch.setattr(
        helix_setup, "examine", lambda _r: next(states))
    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    helix_setup.install(vendor)
    pip_calls = [entry for entry in recorded
                 if str(entry[0][0]).endswith("pip")]
    assert pip_calls, "the pip install must run"
    kwargs = pip_calls[0][1]
    assert kwargs.get("capture_output") is True
    assert kwargs.get("text") is True


def test_install_creates_the_base_tree(tmp_path, monkeypatch):
    calls = []
    states = iter([
        (["venv missing"], {"venv": "absent", "import": "unavailable"}),
        ([], {"venv": "present", "import": "ok"}),
    ])

    def fake_examine(_root):
        calls.append(1)
        return next(states)

    def fake_run(_cmd, **_k):
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(helix_setup, "examine", fake_examine)
    monkeypatch.setattr(helix_setup.subprocess, "run", fake_run)
    problems, _status = helix_setup.install(tmp_path)
    assert problems == []
    assert (tmp_path / "tools" / "helix").is_dir()
