# Design: port-helix-self-improving

## Context

The lab runs the feature-pipeline skill for every change. The pipeline holds
no measured record of the agents that own its tasks: no registry, no eval
cases, no rounds, no promotions. The upstream repository
`cxbxmxcx/self-improving-agents` ships the Helix framework with ten
primitives and an offline improver whose default keeps a human on the
promotion gate. The user chose maximal fidelity: every file under `helix/`,
plus `helix_web/`, `agents/`, and the upstream `tests/` suite as vendor
copies, byte-identical to pin
`16283a8455683b297b0904457466ec1ce8f84c98`.

## Goals / Non-Goals

Goals:

- G1: byte-identical vendor copies with the pin, the license, the trim
  method, and the cut list recorded in `VENDOR.md`.
- G2: one thin lab-owned CLI over the agents registry, hermetic by default.
- G3: step 8.5 on every invocation, with a cheap minimum update for small
  tasks.
- G4: records as version-controlled JSON under `reports/helix/`. The SQLite
  archive stays untracked runtime state.
- G5: the gated vendor lane proves the copies run their own suite.

Non-goals: auto-promotion, the upstream `metacognition/` harness, lab wiring
for the Streamlit UI lanes, and any fine-tuning path. The upstream thesis is
strict-external-to-the-model, and the port keeps it.

## Container view

Assumptions: container level, ASCII, lightweight C4-inspired rigor. The
skill asks about format and rigor. The pipeline answered neither, so the
choices land here as recorded assumptions.

```
[operator]
   |  runs /feature-pipeline with a task
   v
[feature-pipeline skill, step 8.5]
   |  examines
   |--------------> [agents registry  tools/helix/agents.json]
   |                        |  agent id, task domain, asset paths
   | invokes                v
   +--------> [helix_lab CLI (owned, stdlib, tools/helix/helix_lab.py)]
                   |  lazy import through the venv
                   v
              [Helix framework (vendor copy tools/helix/helix)]
                   |  artifacts, signals, search, archive API
                   v
              [SQLite archive  reports/helix/<agent>/  (untracked)]
   ^  | JSON round summaries + promotion records (committed)
   |  v
   +-- [operator] promote names the candidate (human gate)

[z.ai endpoint, opt-in behind ZAI_API_KEY] <-- live round only
[scripted/recorded judges] <-- hermetic default, no network
[gated vendor lane: upstream tests via the venv, CWD tools/helix]
```

Bullets:

- Boundary: the vendor copies hold upstream code. The owned surface is the
  CLI, the registry, the skill, and the records.
- Responsibility: the framework owns the loop mechanics. The CLI owns the
  lab contract: registry, records, exit codes.
- Key relationships: the CLI lazy-imports the framework through the venv.
  Rounds land JSON records the operator reads. The promotion gate stays with
  the operator.
- Open questions: which artifact id each agent improves first, and whether
  the UI lanes get lab wiring. Both wait for later changes.

## Decisions

- D1: vendor layout. The copies land as `tools/helix/{helix,helix_web,
  agents,upstream_tests}`. The import layout works because the upstream
  `helix/__init__.py` is a docstring-only module and the upstream
  `tests/__init__.py` puts the vendor root on `sys.path`, the upstream
  conftest pattern. The lane runs from `tools/helix/` as the working
  directory, because one upstream web test reads a relative path. The
  alternatives: a stdlib rewrite and a pruned copy. The user rejected both
  by choosing maximal fidelity.
- D2: the lab CLI is one stdlib module, `tools/helix/helix_lab.py`, with
  lazy framework imports. Alternatives: a driver inside the vendored tree
  (rejected: the owned-gates surface grows) and a separate `tools/helix_lab/`
  directory (rejected: the contract sits beside the copies it drives).
- D3: the quality gates hold the owned files only. Crapper, dryer, the
  mutator, and the coverage floor run over `helix_lab.py` and the lab tests.
  The vendor copies stay outside the owned-gate scope. The upstream suite is
  their gate, and a later change can extend the saturation ratchet over the
  CLI. Alternative: gate the vendored code now (rejected: more than one
  hundred modules the lab did not author).
- D4: records. Round summaries and promotion records are JSON under
  `reports/helix/<agent>/` and stay version-controlled. The SQLite archive
  stays untracked. Alternative: commit the archive (rejected: binary churn.
  The house precedent holds committed stores as JSON).
- D5: lanes. The default lane uses the scripted and recorded judges of the
  upstream replay pattern, so the root suite stays hermetic. The live lane
  needs `ZAI_API_KEY` and an explicit live choice, and every role pins
  glm-5.3-flash per ADR 0011.
- D6: step 8.5. The step lands before the test gates and carries the
  create-or-update contract with the cheap minimum: a registry line, the
  domain, and one outcome record. A round stays a manual command. Fast mode
  keeps the step per ADR 0016.
- D7: CI wiring. The coverage list and the ruff list in
  `.github/workflows/tests.yml` gain the new owned files, and the
  `pytest.ini` e2e marker text gains `HELIX_VENDOR_E2E`. Both files sit in
  the protected set, so the implementation pull request carries
  `gate-integrity: acknowledged`.

## Lesson citations

The plan pulled every memory lesson whose problem line names a touched
surface. Citations:

- `long-generation-degeneration`: long single-call writes degenerated twice
  this session already. Every artifact write in this change splits into
  short calls, and every artifact gets a read from disk or a gate run.
- `quality-gates-local-run`: the gates read false zero coverage without
  path-keyed lcov. The gate runs over `helix_lab.py` use path-keyed lcov
  before crapper.
- `mutation-lcov-freshness` and `vendored-mutator-ignores-pragmas`: the
  mutation run regenerates lcov per surface and mutates `helix_lab.py` only.
- `mutator-overlay-import-rule`: the `sys.path` insert lives in the
  conftest with `absolute()`. A test-module insert makes every mutant
  survive.
- `worktree-venv-symlinks` and `pep660-editable-venvs-pin-the-primary`:
  worktree gate runs symlink interpreter-only venvs. The helix venv is a
  target-built venv, so worktree runs that need it build their own.
- `spec-ste-hook-worktree-gap`: the Write hook cannot see worktree paths.
  The run executes the STE pytest gate before every push of openspec text.
- `ste-gate-blockquotes-need-fences`: verbatim quotes with rule-breaking
  text go inside fenced code blocks.
- `commit-message-files-and-add-A`: the run stages files explicitly and
  keeps message files out of the staged set.
- `github-push-account-on-this-host`, `gate-body-lines-before-push`,
  `never-merge-on-red`, `watch-loops-merge-only-on-asserted-verdicts`,
  `cardinals-drift-until-verified`: the push, body-line, and merge rules of
  Steps 10 through 13 apply unchanged.
- `crm-port-workflow` and `port-unrelated-histories-staging`: this is a
  port. The run diffs the staged set against the expected set before the
  first commit, because a wholesale copy stages the whole tree at once.
- `never-reuse-real-secrets-as-fixtures`: the eval-case fixtures carry
  synthesized strings, never real key shapes.
- `worktree-shell-guard` and `background-launches-keep-cwd`: plain single
  git commands from the worktree root, and explicit cd in background
  launches.

## Risks / Trade-offs

- [Heavy venv: the embedding stack pulls a large download] -> the unit
  installs it once, the root suite never needs it, and README and VENDOR.md
  document the size.
- [First vendor lane run downloads the embedding model] -> VENDOR.md names
  the download, and the lane is opt-in.
- [Vendor drift] -> the byte-identical scenario plus the recorded pin. Any
  update rides a new port change with a new pin.
- [Step 8.5 noise on tiny tasks] -> the minimum update is two small writes,
  and the skill text pins the minimum.
- [Degenerated writes] -> split writes and disk verification, exercised
  twice in this session.
- [Schema drift between the lab archive and upstream] -> the lab reads the
  JSON records for `history`. The archive schema stays upstream-owned.

## Migration Plan

The proposal pull request merges to `main` first. The implementation branch
cuts from it, in its own worktree. The implementation lands the vendor
copies, the venv unit, the CLI, the skill, the pipeline step, the tests, and
the CI wiring, then the gates run, and the pull request carries
`gate-integrity: acknowledged`. The archive pull request follows the
implementation merge. Rollback: the tree change is additive, and a revert of
the implementation pull request removes it.

## Open Questions

- Which artifact id each agent improves first. A system prompt per agent is
  the natural first target. The first real agent creation settles it.
- Whether the saturation ratchet extends over `helix_lab.py` after the
  first rounds. A later change decides.
- Whether the Streamlit UI lanes get lab wiring. Not in this change.

## Builder check

A fresh builder agent read the eight artifacts and sorted its questions. 21
questions were answered in the artifacts. 19 questions were minor, and the
defaults below settle them. One question was the operator's, and the layout
fix dissolves it.

- The operator question: the per-agent asset path collided with the vendored
  `agents/` copy. The lab asset tree moves to `tools/helix/lab_agents/`.
  Byte-identity stays strict: no copy carries a lab-owned file. The spec
  carries the separation as a scenario.
- Settled minors: the eval cases are JSON and the README records the shape.
  `update` appends one UTC-timestamped outcome record per invocation.
  `history` reads those records. An unknown agent id exits 2 and names
  `create`. Step 8.5 runs the CLI, never a direct registry edit. The
  registry shape is `{id: {domain, assets_dir}}`. The live flag on `round`
  is `--live`. The setup unit id is `helix-venv`. CI never sets
  `HELIX_VENDOR_E2E`. The lane pytest runs with an owned ini so the root
  addopts stay out. The ruff list gains the CLI and the new test directory.
  Apache-2.0 redistribution carries the upstream `LICENSE` file. An extra
  upstream exclusion rides with a recorded reason in `VENDOR.md`. The
  seeded example agent owns the neutral domain `example`.
