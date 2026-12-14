# tools/helix — the Helix self-improving agents

The lab copy of the Helix framework from
`github.com/cxbxmxcx/self-improving-agents` (Apache-2.0, pinned). The
provenance, the trim, and the cut list live in `VENDOR.md`. This
directory carries one lab-owned CLI, one agents registry, and the
per-agent assets. The improvement loop records candidates, and a human
command records each promotion. The spec for the behavior lives at
`openspec/specs/self-improving-agents/` after archive.

## Layout

- `helix/`, `helix_web/`, `agents/`, `upstream_tests/` — vendor copies,
  byte-identical to the pin. Do not edit them.
- `helix_lab.py` — the lab-owned CLI (stdlib-only at import).
- `agents.json` — the agents registry: `{id: {domain, assets_dir}}`.
- `lab_agents/<id>/` — per-agent assets: `eval_cases.json` and
  `genesis_prompt.txt`.
- `requirements.txt` — the trimmed upstream requirements.

## Setup

The project-setup registry unit `helix-venv` owns the venv build:

```
python3 tools/helix_setup/helix_setup.py --install
```

The venv lands at `tools/helix/.venv` and stays untracked. The install
pulls the framework stack; the first live or smoke run may also fetch
the embedding model that the upstream README documents.

## Commands

All commands run from the repository root:

```
tools/helix/.venv/bin/python tools/helix/helix_lab.py create <id> --domain <domain>
tools/helix/.venv/bin/python tools/helix/helix_lab.py update <id> --task <slug> --outcome <win|loss|neutral> --ref <git-ref>
tools/helix/.venv/bin/python tools/helix/helix_lab.py round <id>
tools/helix/.venv/bin/python tools/helix/helix_lab.py round <id> --live
tools/helix/.venv/bin/python tools/helix/helix_lab.py promote <id> <candidate>
tools/helix/.venv/bin/python tools/helix/helix_lab.py status --json
tools/helix/.venv/bin/python tools/helix/helix_lab.py history <id>
```

Exit codes: 0 on success, 2 on an operational failure. A failure message
names one next action. `--json` gives machine output on every command.

## Lanes

- Hermetic default. A round with no `ZAI_API_KEY` runs the scripted
  judge and makes no network call.
- Live lane. `round <id> --live` needs `ZAI_API_KEY`. Every role pins
  glm-5.3-flash. Do not start a live round in the z.ai peak window
  (Monday to Friday, 14:00 to 18:00 SGT).
- Vendor smoke lane. The e2e test under `tests/` runs the upstream
  suite through the venv when `HELIX_VENDOR_E2E=1`:

```
HELIX_VENDOR_E2E=1 tools/zai_routing_audit/.venv/bin/python \
  -m pytest tests/helix_lab -m e2e -k vendor
```

The lane runs pytest from `tools/helix/` as the working directory with
an owned ini, so the root addopts stay out. It ignores the upstream
modules that import the excluded trees; the set lives in `VENDOR.md`.

## Records

Round summaries and promotion records land as JSON files under
`reports/helix/<agent>/` and stay version-controlled. `history <id>`
reads them. The SQLite archive under the same directory is untracked
runtime state.
