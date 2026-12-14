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


@pytest.mark.e2e
def test_vendor_smoke_runs_the_upstream_suite():
    if os.environ.get("HELIX_VENDOR_E2E") != "1":
        pytest.skip("HELIX_VENDOR_E2E is not set")
    python = VENDOR_ROOT / ".venv" / "bin" / "python"
    if not python.is_file():
        pytest.skip("the helix venv is not built")
    argv = [
        str(python), "-m", "pytest", "-q",
        "-c", "lab_pytest.ini", "-p", "no:cacheprovider",
    ]
    for name in IGNORED:
        argv.append(f"--ignore=upstream_tests/{name}")
    argv.append("upstream_tests")
    done = subprocess.run(
        argv, cwd=str(VENDOR_ROOT), capture_output=True, text=True,
        timeout=1800,
    )
    assert done.returncode == 0, (
        done.stdout[-3000:] + "\n" + done.stderr[-1000:]
    )
