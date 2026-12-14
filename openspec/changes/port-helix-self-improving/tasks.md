## 1. Vendor copies

- [x] 1.1 Create `tools/helix/` and copy the upstream `helix/` package into it at pin `16283a8455683b297b0904457466ec1ce8f84c98`.
- [x] 1.2 Copy the upstream `helix_web/` and `agents/` packages under the same names, and the upstream `tests/` suite as `upstream_tests/`.
- [x] 1.3 Verify the four copies are byte-identical to the pin with one diff command, and record the verdict.
- [x] 1.4 Write `tools/helix/VENDOR.md` with the pin, the Apache-2.0 license, the import-scan trim method, and the cut list. Copy the upstream `LICENSE` beside it.
- [x] 1.5 Write `tools/helix/README.md` with the commands, the lanes, and the eval-case shape.

## 2. Venv and setup unit

- [x] 2.1 Write `tools/helix/requirements.txt` from the upstream root requirements minus `instructor` and `pypdf`, and record the scan that derives the trim.
- [x] 2.2 Add the registry unit with the id `helix-venv` for the venv build to `tools/project_setup/registry.json`.
- [x] 2.3 Add the setup doctor under the house contract. The default run examines and reports. The flags are `--install`, `--json` with `ok`, and `--repo-root`. Exit codes are 0 and 2.
- [x] 2.4 Reflect the new unit in `.claude/skills/project-setup/SKILL.md`.
- [ ] 2.5 Build the venv through the unit and confirm the interpreter imports the framework package.

## 3. Lab CLI and registry

- [x] 3.1 Write `tools/helix/agents.json` and the per-agent asset tree under `tools/helix/lab_agents/`. Add the ignore rules for `tools/helix/.venv/` and the SQLite archive path.
- [x] 3.2 Write `tools/helix/helix_lab.py`. The CLI carries the six commands and lazy framework imports. `--json` gives machine output. Success exits 0. A failure exits 2 and names one next action.
- [ ] 3.3 Seed one example agent with eval cases and a genesis artifact. Run one scripted-judge round and one promote as the smoke run.

## 4. Tests and gates over the owned files

- [x] 4.1 Write hermetic unit tests for the CLI under `tests/helix_lab/`, at full line and branch coverage of new code.
- [x] 4.2 Add the gated e2e smoke test under `tests/`. The test runs the upstream suite through the venv with `HELIX_VENDOR_E2E=1`. The working directory is `tools/helix/`.
- [x] 4.3 Run the quality gates over `helix_lab.py`. The gates are crapper, dryer, the mutator on an out-of-tree copy, and the complexity examination.
- [x] 4.4 Extend `.github/workflows/tests.yml` coverage and ruff lists, and the `pytest.ini` e2e marker text with `HELIX_VENDOR_E2E`.

## 5. Harness surfaces

- [x] 5.1 Write `.claude/skills/self-improving-agent/SKILL.md` with the trigger, the commands, and the reading rules.
- [x] 5.2 Add step 8.5 to `.claude/skills/feature-pipeline/SKILL.md` with the create-or-update contract, the fast-mode sentence, and no skip clause.
- [x] 5.3 Add the Projects entry for `tools/helix` to `CLAUDE.md`.

## 6. Delivery

- [x] 6.1 Run the full hermetic suite plus `openspec validate port-helix-self-improving --type change --strict`.
- [ ] 6.2 Diff the staged set against the expected set before the first commit.
- [x] 6.3 Open the implementation pull request with the summary, the test plan, and the line `gate-integrity: acknowledged`.
- [ ] 6.4 Merge after green, delete the branch, and open the archive change through `/opsx:archive`.
