"""The gated vendor smoke lane.

The lane runs the upstream suite through the helix venv only with
HELIX_VENDOR_E2E=1. The root suite stays hermetic: without the
variable the test skips, and no venv import happens.
"""

import os
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).absolute().parents[2]
VENDOR_ROOT = REPO_ROOT / "tools" / "helix"

# The upstream modules that import the excluded upstream trees. The
# reasons live in tools/helix/VENDOR.md.
IGNORED = (
    "test_ch05_memory_harness.py",
    "test_ch05_traffic.py",
    "test_ch06_legacy_scaffold.py",
    "test_ch06_learner_search.py",
    "test_ch06_learning_search.py",
    "test_ch06_reasoning_floor.py",
    "test_ch07_calendar_desk.py",
    "test_ch07_copy_check.py",
    "test_ch07_listings.py",
    "test_ch07_mechanism_runtime.py",
    "test_ch07_seed_mechanisms.py",
    "test_studio_memory_walkthrough.py",
)


def _lane_python(root, env_value):
    """Return the venv interpreter when the lane may run, else None."""
    if env_value != "1":
        return None
    python = root / ".venv" / "bin" / "python"
    if not python.is_file():
        return None
    return str(python)


def _lane_argv(python):
    """Return the lane command for one interpreter."""
    argv = [
        python, "-m", "pytest", "-q",
        "-c", "lab_pytest.ini", "-p", "no:cacheprovider",
    ]
    for name in IGNORED:
        argv.append(f"--ignore=upstream_tests/{name}")
    argv.append("upstream_tests")
    return argv


@pytest.mark.e2e
def test_vendor_smoke_runs_the_upstream_suite():
    python = _lane_python(VENDOR_ROOT, os.environ.get("HELIX_VENDOR_E2E"))
    if python is None:
        pytest.skip("the vendor lane is not armed")
    done = subprocess.run(
        _lane_argv(python),
        cwd=str(VENDOR_ROOT), capture_output=True, text=True,
        timeout=1800,
    )
    assert done.returncode == 0, (
        done.stdout[-3000:] + "\n" + done.stderr[-1000:]
    )


def test_lane_skips_without_the_variable(monkeypatch, tmp_path):
    monkeypatch.delenv("HELIX_VENDOR_E2E", raising=False)
    assert _lane_python(tmp_path, None) is None
    assert _lane_python(tmp_path, "0") is None


def test_lane_skips_without_the_venv(monkeypatch, tmp_path):
    monkeypatch.setenv("HELIX_VENDOR_E2E", "1")
    assert _lane_python(tmp_path, "1") is None


def test_lane_argv_carries_the_ignores_and_the_ini():
    argv = _lane_argv("python")
    assert "-c" in argv and "lab_pytest.ini" in argv
    ignored = [part for part in argv if part.startswith("--ignore=")]
    assert len(ignored) == len(IGNORED)
    assert argv[-1] == "upstream_tests"
