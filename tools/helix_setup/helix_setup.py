"""Setup doctor for the Helix vendor copy and its venv.

The check examines the four vendor copies, the provenance record, the
requirements file, and the venv import. Read-only by default. --install
builds the venv and installs the trimmed requirements. --json prints a
report with an ok field. Exit 0 wired and 2 broken.

Usage:
    python3 tools/helix_setup/helix_setup.py --repo-root . [--install] [--json]
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

COPIES = ("helix", "helix_web", "agents", "upstream_tests")
PIN = "16283a8455683b297b0904457466ec1ce8f84c98"


def _check_import(base):
    """Return True when the venv interpreter imports the framework."""
    code = "import sys; sys.path.insert(0, ''); import helix, litellm"
    done = subprocess.run(
        [str(base / ".venv" / "bin" / "python"), "-c", code],
        cwd=str(base), capture_output=True, check=False,
    )
    return done.returncode == 0


def examine(root):
    """Return (problems, status) for the vendor wiring at this checkout."""
    problems = []
    status = {
        "copies": "present", "provenance": "present",
        "requirements": "present", "venv": "absent", "import": "unavailable",
    }
    base = root / "tools" / "helix"
    if not base.is_dir():
        problems.append(
            "tools/helix/ is missing. Run the vendor copy step of the "
            "port change first."
        )
        status["copies"] = "missing"
        return problems, status
    for name in COPIES:
        if not (base / name).is_dir():
            problems.append(
                f"the vendor copy {name}/ is missing under tools/helix/."
            )
            status["copies"] = "incomplete"
    vendor = base / "VENDOR.md"
    pin_ok = vendor.is_file() and PIN in vendor.read_text(encoding="utf-8")
    if not pin_ok:
        problems.append(
            "VENDOR.md is missing or does not name the pin. Restore it "
            "from the port change."
        )
        status["provenance"] = "broken"
    if not (base / "requirements.txt").is_file():
        problems.append(
            "requirements.txt is missing under tools/helix/. Restore it "
            "from the port change."
        )
        status["requirements"] = "missing"
    if (base / ".venv" / "bin" / "python").is_file():
        status["venv"] = "present"
        if _check_import(base):
            status["import"] = "ok"
        else:
            problems.append(
                "the venv interpreter cannot import the framework. Run "
                "with --install to repair the venv."
            )
            status["import"] = "broken"
    else:
        problems.append(
            "the venv is missing. Run with --install to build it."
        )
    return problems, status


def install(root):
    """Build or repair the venv, then re-examine."""
    problems, status = examine(root)
    if status["venv"] == "present" and status["import"] == "ok":
        return problems, status
    base = root / "tools" / "helix"
    base.mkdir(parents=True, exist_ok=True)
    built = subprocess.run(
        [sys.executable, "-m", "venv", str(base / ".venv")],
        capture_output=True, text=True, check=False,
    )
    if built.returncode != 0:
        problems.append(
            "the venv build failed: " + built.stderr.strip()[:200]
        )
        return problems, status
    pip_cmd = [str(base / ".venv" / "bin" / "pip"), "install", "-q",
               "-r", str(base / "requirements.txt")]
    installed = subprocess.run(pip_cmd, capture_output=True, text=True,
                               check=False)
    if installed.returncode != 0:
        problems.append(
            "the pip install failed: " + installed.stderr.strip()[:200]
        )
        return problems, status
    return examine(root)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.repo_root).absolute()
    if args.install:
        problems, status = install(root)
    else:
        problems, status = examine(root)
    ok = not problems
    if args.json:
        print(json.dumps({"ok": ok, "status": status,
                          "problems": problems}))
    else:
        for problem in problems:
            print(f"problem: {problem}")
        if ok:
            print("helix vendor wiring is complete")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
