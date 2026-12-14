## Why

The pinned upstream repository `cxbxmxcx/self-improving-agents` carries the reference implementation of the HelixAgent architecture. The repository is the companion to the Manning book *Self-Improving Agents* by Micheal Lanham. Its `SPEC.md` defines ten primitives: artifact, trajectory, signal, search, archive, agent loop, memory, eval, human-in-the-loop, and observability bus. The archive keeps every measured candidate with its lineage and its measurements. In the offline default, a human promotes one candidate to the live champion.

The lab records handover notes and session lessons today. No record holds the measured history of an agent: its versions, its eval cases, its rounds, and its promotions. No pipeline run consults such a record or updates one. The port adds that record and the loop that maintains it. The pipeline examines the registry on every invocation. Each task records its outcome with the agent that owns the task.

## What Changes

- Copy the upstream `helix/` package as-is into `tools/helix/helix/`, at commit `16283a8455683b297b0904457466ec1ce8f84c98` (2026-11-14, Apache-2.0).
- Copy the upstream Observatory package `helix_web/` and the upstream example agents `agents/` into `tools/helix/` under the same names. Copy the upstream root `tests/` suite into `tools/helix/` as `upstream_tests/`. The four copies stay byte-identical to the upstream pin. The upstream directories `chapters/`, `chapter_appendices/`, `metacognition/`, `ingestion/`, and `data/` stay out.
- Add `tools/helix/requirements.txt`. The file lists the upstream root requirements minus the two packages that no vendored file imports: `instructor` and `pypdf`. An import scan of the vendor copies derives the trim, and `VENDOR.md` records the method. `sentence-transformers` stays, because the framework imports it lazily. A new project-setup registry unit builds the untracked venv `tools/helix/.venv` from this file.
- Add the lab-owned CLI `tools/helix/helix_lab.py`. The CLI is stdlib-only. It imports the vendor copies only when a command needs them. The commands are `create`, `update`, `round`, `promote`, `status`, and `history`. `--json` gives machine output. The command exits 0 on success. The command exits 2 on an operational failure, and the failure message carries one next action. An absent venv names the setup command as the remediation.
- Add the agents registry `tools/helix/agents.json`. The registry maps each agent id to its task domain. Per-agent assets live under `tools/helix/lab_agents/<id>/`: the eval cases and the genesis artifact content. Round summaries and promotion records land as JSON files under `reports/helix/<agent>/` and stay version-controlled. The SQLite archive stays untracked runtime state.
- Promotion stays a human gate. The `round` command records candidates. The `promote` command records one promotion. This change adds no auto-promotion.
- Live LLM rounds are opt-in. They call the z.ai OpenAI-compatible endpoint with the `ZAI_API_KEY` environment variable. The default lane is hermetic: scripted and recorded judges replace the model, in the pattern of the upstream replay tests.
- The vendor smoke lane runs the upstream suite through the venv interpreter behind `HELIX_VENDOR_E2E=1`. A lab-owned e2e test under `tests/` examines the variable and runs the suite. The lane ignores the upstream test modules that import the excluded upstream trees. The lane runs from `tools/helix/` as the working directory. A first lane run downloads the embedding model that the upstream README documents.
- Add the skill `.claude/skills/self-improving-agent/SKILL.md`. The skill states when to run the CLI and how to read the results.
- Add step 8.5 to the `feature-pipeline` skill, before the test gates. On every invocation the run examines the agents registry. When no agent owns the task, the run creates one. When one agent owns the task, the run updates it. The update writes the agent id, the task domain, and one outcome record for the invocation. The improvement rounds stay a manual command. The step runs in fast mode too, and it carries no skip clause.
- Add `tools/helix/README.md` and `tools/helix/VENDOR.md`. `VENDOR.md` carries the provenance, the pin, the license, the trim method, and the cut list. The upstream `LICENSE` file joins `tools/helix/` for the redistribution terms. `CLAUDE.md` gains a Projects entry. `.claude/skills/project-setup/SKILL.md` reflects the new unit.
- Extend `.github/workflows/tests.yml`. The coverage list gains `tools/helix/helix_lab.py`, and the ruff list gains the new test directory. The `pytest.ini` e2e marker text gains the `HELIX_VENDOR_E2E` gate variable. These two files are protected gate paths. The implementation pull request body carries the line `gate-integrity: acknowledged`.

## Capabilities

### New Capabilities

- `self-improving-agents`: the Helix framework copies and the lab surface that runs them. The capability pins the vendor copies to the upstream commit and the Apache-2.0 license. It pins the venv and its registry unit, the CLI commands and the exit contract, the agents registry, and the per-agent asset layout. It pins the human promotion gate, the hermetic default lane, the opt-in live lane, the `reports/helix/` record home, and the vendor smoke lane. The skill directory keeps the singular name `self-improving-agent`. The capability keeps the plural name `self-improving-agents`. The difference is deliberate.

### Modified Capabilities

- `intent-driven-harness`: the `feature-pipeline` skill gains step 8.5 before the test gates. The step makes every pipeline run examine the agents registry. The run creates an agent when no agent owns the task. The run updates the owning agent otherwise. The update writes the agent id, the task domain, and one outcome record for the invocation. The step runs in fast mode too, and it carries no skip clause.

## Impact

- New tree: `tools/helix/` with the vendor copies, `helix_lab.py`, `requirements.txt`, `agents.json`, and the `agents/` asset tree. New JSON records under `reports/helix/`.
- Harness edits: the new `.claude/skills/self-improving-agent/SKILL.md`, the step 8.5 edit in `.claude/skills/feature-pipeline/SKILL.md`, and a Projects entry in `CLAUDE.md`.
- Setup: `tools/project_setup/registry.json` gains one unit, and `.claude/skills/project-setup/SKILL.md` reflects it. A clean clone runs the unit and builds `tools/helix/.venv`.
- Dependencies: the venv installs the trimmed requirements file. The root suite gains no new dependency, because `helix_lab.py` is stdlib-only.
- Tests: new hermetic tests for the CLI run under `tests/helix_lab/`, and the new pipeline-text assertions run under `tests/claude_infra/`. The root suite never imports the venv. The upstream suite runs only through the gated e2e test.
- Protected paths: the diff touches `pytest.ini` and `.github/workflows/tests.yml`. The implementation pull request body carries `gate-integrity: acknowledged`.
- Governance: the dspy-gate registry declares only ticket-triage. This change is ungoverned, and the ordinary quality gates apply.
- No hook change: `.claude/hooks/` and `.claude/settings.json` stay untouched.
- Merge method: the proposal pull request merges to `main` before implementation starts. The implementation pull request merges before the archive pull request.
