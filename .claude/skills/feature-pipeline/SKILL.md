---
name: feature-pipeline
description: Full delivery pipeline for ANY prompt that asks to build, add, implement, fix, refactor, automate, or change something in this repository — isolated branch, spec capture with OpenSpec, ASIT-guided design, standalone code, unit tests at maximum coverage, cyclomatic complexity ≤ 10, mutation with no survivors, Claude tool and skill, docs, adversarial pull/merge-request review, merge, and cleanup, on any version control system. Invoke for every request that changes repository files; skip only for purely informational questions that change nothing. The `fast:` prefix in the arguments selects fast mode for a prototype run.
---

# Feature delivery pipeline

Take any repository change from prompt to merged review. Every step is mandatory
unless it genuinely doesn't apply (a docs-only task has no MCP tool); when
skipping one, say which and why.

## Fast mode

The `fast:` prefix in the arguments selects fast mode for one invocation:
`/feature-pipeline fast: <task>`. Runs without the prefix keep the full
flow. The mode never switches mid-run. Fast mode serves the 1-1
decomposition sessions: the run ships a working prototype in minutes,
and the debt goes to one dedicated issue.

Fast mode skips these steps. A skipped step that applies to the task
becomes one debt item. A step that does not apply to the task is not a
skip:

- Step 1.5: no OpenSpec change, no proposal pull request, no archive.
- Step 3: no new tests and no coverage target. The existing suite stays
  the merge bar.
- The quality gates: crapper, dryer, the mutator, and the complexity
  gate.
- Step 12: no agent dispatches. The plan review and the result review
  run inline in one agent.
- Steps 4, 6, and 7: no MCP wrapper, no README, no CLAUDE.md update.

A fast task that touches a capability in the dspy-gate harness registry
runs the normal flow. A fast task that touches a protected gate path
keeps the `gate-integrity: acknowledged` rule.

Fast mode keeps these steps:

- Step 1: the branch and the pull request. The run merges the pull
  request when the local suite is green, and it does not wait for CI.
  Branch protection removes this rule: when protection holds the merge,
  the run waits for the green CI result.
- The smoke run of the deliverable, and the `sec-scan --diff` scan.
- Step 8.5: the self-improving agent create-or-update decision runs in
  fast mode too.
- The reduced Step 13: open the debt issue, merge, delete the branch,
  and resync the mainline.

Before the merge, the run opens one technical debt issue from the
`tech-debt` template at `.github/ISSUE_TEMPLATE/tech-debt.md`. The issue
title starts with `tech-debt:`. The issue lists every skip as one debt
item with a next action, and it carries one item for the unwaited
CI run. The pull request body carries `fast-mode: <issue-url>` and no
close keyword for the issue. The debt issue replaces the handover issue
in fast mode, and its Telemetry section carries the handover-telemetry
block when the run produced observations. The issue stays open until a
normal-pipeline run pays the items. The peak-hours gate denies agent
dispatches in the window. Fast mode makes no dispatches, so the window
does not block it.

## Cross-cutting rules

Stated once, here: they govern every step, including steps added later — never
copy them into individual steps.

### Inner loop — plan, review, implement, review

Every step that makes a design decision or builds an artifact (code, tests,
config, hook, docs) runs:

1. **Plan** — approach, files, shape, edge cases, failure modes; run the ASIT
   pass before adding anything.
2. **Review the plan** — consult prior lessons first (`MEMORY.md`/memories,
   CLAUDE.md invariants, recent reflections). Read the memory index. Pull
   every lesson whose problem line names a touched surface. Cite each
   pulled lesson by name in the plan. The review round raises one review
   finding per plan for an uncited owned surface. The finding names every
   uncited owning lesson. Then critique against the requirement, CLAUDE.md,
   and reality; fix. Escalate with risk: independent
   adversarial review (Step 12 machinery) for a risky step; a decision
   tournament (several independent attempts, judged and synthesized) for a
   genuine fork (several valid architectures, ambiguous requirements,
   high-risk draft); an evolutionary or iterative search when a runnable
   numeric eval exists and the search space is large. Use the matching skill
   (`decision-tournament`, `evolutionary-optimization`, `session-reflection`)
   when this session's skill listing offers it; otherwise run the pattern
   inline. For clarification, use `grill-me`. For the review round, draft with
   the `adversarial-author` agent and challenge with `adversarial-reviewer`.
   Name the model on every agent dispatch when the harness allows it. Give
   the final whole-diff review to the strongest available model. Judge cost
   by turn count, not token price. On the z.ai serving path,
   the probes found one model behind every name they sent. A dispatch
   override changes the label, not the served model. The label still
   sets the credit cost. Run the zai-routing-audit probes before you
   trust a model label.
   Surface directions that are the user's call (ExitPlanMode).
   Every agent brief carries the dispatch checklist: the task verbatim,
   the state with the rejected options, the file pointers, the expected
   output shape, and one narrow command that retrieves anything
   truncated.
3. **Implement** the corrected plan.
4. **Review the result** — run it, read the diff, check the gates; fix. When
   the run exercised the rule of a cited lesson and confirmed or refuted
   it, append the attempt (date, session, trigger, prediction, observation,
   setting, verdict) to that lesson's ledger in this session. Open a new
   lesson only for a new problem. At most
   2 refinement rounds, each driven by a new external signal (failing test,
   review finding, measured regression) — iterating without one degrades output
   (Huang et al. 2023).

A run that crosses several steps keeps its state in a `plan_exec` ledger.
The run starts the ledger at the first step and appends one entry at each
step boundary, so a compaction keeps the state. The
`openspec-apply-change` skill owns the ledger commands.

A task with a long input keeps the input in a file and reads it with
targeted, bounded reads. The run never pastes whole documents into the
conversation.

Scale ceremony to risk: most steps need one critique, not a tournament;
mechanical ones (branching, typo fixes) need only a sanity check.

### ASIT — solve inside the closed world

Apply ASIT (Advanced Systematic Inventive Thinking) to every problem — design,
code generation, bug fixes, review findings, harness fixes. Solutions built from
what already exists keep entropy and complexity bounded.

- **Closed World** — list the problem world (components in the system and its
  immediate environment) and solve by reorganizing it; add no new *kind* of
  component. A genuinely new module, class, public API, dependency, service,
  config key, flag, hook, or skill needs a plan line saying why no tool below
  avoided it.
- **Qualitative Change** — name the main problem factor (the variable driving
  the undesired effect). Prefer solutions insensitive to it, or that turn it
  into a benefit, over ones that merely dampen it (retries, sleeps, longer
  timeouts, special cases).

| Tool | Move | In code |
|---|---|---|
| 1. **Unification** | Assign a new use to an existing component | Give an existing function, type, registry, table, or hook the new job |
| 2. **Multiplication** | Add a slightly modified copy of an existing object | Another instance, config, pack, or interface implementation — parameterized, never copy-pasted |
| 3. **Division** | Divide an object and reorganize its parts | Split a function over complexity 10; separate pure logic from I/O; reorder or re-time steps |
| 4. **Breaking Symmetry** | Make a symmetric situation asymmetric | Common-case fast path plus explicit rare path; distinct handling at trust boundaries, for reads vs. writes |
| 5. **Object Removal** | Remove an object; assign its action to an existing one | Delete a wrapper, layer, flag, cache, or dependency; let an existing component do its job |

Prefer removing or reusing (5, 1) over restructuring (3, 4) over adding (2); a
brand-new component comes last. Small steps just ask "can something existing do
this, or can something go?"; substantial ones walk all five tools. In review,
any new component without a plan justification is removed or unified.

### ub-mode discipline — make it work, then make it right

The `ub-mode` skill carries the reduced discipline in three phases: First Make
it Work, Then Make it Right, Practice. Run every change through the three
phases. The skill owns the full text, and this section carries the rules the
pipeline lacked:

- **One decision lives in one place.** Ship the smallest edit that solves the
  problem (Laziness Protocol).
- **Get the data shape right before you write the logic.** Do first whatever
  helps every later phase (Foundational Thinking).
- **Do not bolt a new requirement onto the old design.** Ask what you would
  build if the feature existed from the start. Think it through, and deliver
  it in pieces (Redesign From First Principles).
- **Attack the premise.** When two fixes that share one premise fail the same
  gate, write that premise in one sentence. Remove the imbalance, and start no
  other fix until you finish that.
- **Subtract before you add.** Take complexity out before you add anything.

### Quality gates — every change touching code, hook scripts included

- **Default Python gates in this repository**: `tools/crapper/crapper
  --threshold 10` holds CRAP at 10 or less (exit 2 above), `tools/dryer/dryer
  --threshold 0.8 --fail-above` passes when no pair at or above 0.8 is
  reported, and `tools/mutator/mutator` (exit 3 on a survivor) runs the
  mutation gate next to `mutmut`. Use `--changed` for a local run. CI passes
  explicit paths from the pull request diff. CRAP couples complexity and
  coverage, so it complements the complexity checker below.
- **Unit tests, always**, for every new or changed function, method, and class.
  Target 100% line + branch coverage of new and changed code; exclude lines only
  explicitly, with an inline reason. Total coverage never drops — ratchet the
  configured floor (e.g. `fail_under`) up to each new total.
- **Cyclomatic complexity ≤ 10** for every function added or modified, enforced
  by a checker (e.g. ruff `C901` with `max-complexity = 10`, xenon
  `--max-absolute B`, lizard `-C 10`, ESLint `complexity: ["error", 10]`). A
  touched legacy function above 10 is split (Division) in the same change, or
  listed as a follow-up if that's unsafe in scope.
- **Mutation bar: no survivors** on added or modified code (the mutator's
  exit 0) — diff-scoped where the
  tool allows, else per touched module (e.g. mutmut, cosmic-ray, Stryker, PIT,
  cargo-mutants). Timeouts count as killed; an equivalent mutant is excluded
  only with a written per-mutant reason, never by loosening tool config. Each
  survivor is a missing assertion: add tests until it dies. Pre-existing
  survivors outside the diff become follow-ups; the project-wide score only
  ratchets up.
- **Mutate a copy, never the repo.** The suite imports in-tree source (pyproject
  `pythonpath`), so run mutants in an out-of-tree copy (`tools/`, `tests/`,
  `pyproject.toml`) and never add temp tests under the repo's `tests/`. The
  unmutated copy must pass first (else every mutant falsely "dies"); a run that
  kills nothing usually means the tests can't see the mutants.
- **Missing tooling is part of the job**: introduce any absent gate in this
  change — config, setup registration (Step 8), and a CI job if the project has
  CI.

### Spec gates — governed capabilities (dspy-gate)

The `dspy-gate` tool (`tools/dspy_gate/`, the `dspy-gate` skill gives the
commands) governs the capabilities the harness registry
(`tools/dspy_gate/dspy_gate/harness/registry.py`) declares. Capabilities outside
the registry stay with the ordinary gates above. Six gates travel with a
behavior change to a governed capability:

- **Gate 0 — spec lint, proposal flow**: every scenario needs a surface tag,
  and every THEN parses into an assertion or carries a `[judge]` tag with a
  rubric file. Run `python -m dspy_gate lint <change-id>` before the proposal
  PR; `openspec validate <change> --type change --strict` stays part of it.
- **Regeneration rule**: after any edit under `openspec/changes/<id>/specs/`,
  run `python -m dspy_gate regen <change-id>` before implementing code. The
  bridge is the only writer of the GENERATED artifacts; never hand-edit them
  (the protect hook denies it). The change carries `gates.yaml` and `rubrics/`
  as reviewed artifacts.
- **Gate 1 — manifest coverage**: `python -m dspy_gate check-manifest
  <change-id>` proves every scenario has an eval case and every eval case
  cites a scenario. Run it in Step 9; CI runs it on every pull request.
- **Gate 2 — optimize and certify**: for a module with `impl: optimized` in
  the registry, run the optimizer through the CLI and certify on the held-out
  set before the pull request. Tier B certifies only through an opt-in live
  run with `ZAI_API_KEY`; a merge burns no GLM spend.
- **Gate 3 — conformance suites**: the generated Tier-A tests run in the root
  suite; `python -m dspy_gate evals <change-id>` runs the delta suite and the
  frozen suites before the pull request.
- **Gate 4 — freeze at archive**: the archive flow runs the freeze step, which
  copies the eval cases and thresholds beside the capability under
  `openspec/specs/<capability>/`.
- **Gate 5 — re-certification**: any model pin change in `gates.yaml` needs a
  green frozen-suite run after the change. CI compares the pins against the
  certification ledger and fails a pin drift without one.
- **Failure routing**: every gate failure routes to re-optimize, fix the
  harness, change the spec (a new proposal), or repair the environment. The
  gate report names the route.

## Step 0 — Qualify and clarify

- Purely informational (nothing in the repo changes)? Answer directly; skip the
  pipeline.
- Underspecified in a way that changes what you build (purpose, mechanism,
  interface)? Ask 1–3 concrete questions (AskUserQuestion) before coding; never
  fabricate requirements.
- Read CLAUDE.md first — the source of truth for conventions.
- Detect the VCS and review platform; use their native commands throughout.

## Step 0.5 — Placement: core or pack?

Parts of this repo are a stable **core** plus registry-loaded **packs** ("add a
pack, never edit the core"). A change belongs in exactly one; state the verdict.

Seams (registry + base contract + sibling units): a registry file (e.g. an
`__init__.py` exporting a mapping, or a JSON/YAML config list) plus a base
contract (a shared interface every entry implements) plus sibling units that
plug into it. This repo (`lab`) is a personal collection of standalone
projects (`apple/fm/`, `configs/`, …) with no such registry today — plain
core/tool code; go to Step 1. If a split ever forms here, name its actual
registry/base-contract/sibling-unit files in this section instead of this
paragraph.

Verdicts:
- **Pack** — one domain, plugin, or tenant (intent, crew, prompt, corpus, new
  vertical): the pack plus its one registry line; the core flow stays
  untouched. A pack that needs a core edit reveals a missing extension point —
  add the seam, not a special case.
- **Core** — cross-cutting (flow/router, tenancy, memory, guardrails, channels,
  the pack contract). Packs stay interchangeable: no pack name in core code.
- **New seam** — pack-specific with no clean host: a core extension point plus
  the pack using it. Interface change → ask (Step 0); two defensible,
  costly-to-reverse seams → `decision-tournament`.

Downstream: a pack depends only on the core's public contract, never on another
pack (Step 2); a pack change tests the pack in isolation plus the registry
invariant, a core change proves every pack still works (Step 3); a new pack
needs its registry line and any per-pack resources pinned by a hermetic test
that asserts the registry contains exactly the expected pack entries (Step 8).

## Step 0.6 — Surface: is it a Claude Code hook?

A **hook** runs deterministically on a harness event; a skill or MCP tool runs
only when the model chooses to. Recurring automation ("each time / whenever /
before / after X", "automatically run / block / inject Y when Z") is a hook — a
skill saying "always do X" is a wish; a hook enforces it.

- **Events** include `PreToolUse`, `PostToolUse`, `PostToolUseFailure`,
  `UserPromptSubmit`, `PermissionRequest`, `SessionStart`/`SessionEnd`,
  `SubagentStart`/`SubagentStop`, `Stop`, `Setup`, `Notification`,
  `FileChanged`, `PreCompact`, `WorktreeCreate`, and more. The set evolves:
  confirm it via the `update-config` skill or the hooks docs, then pick the
  event that fires exactly when the behavior should run.
- **Config** — `hooks` in `.claude/settings.json` (project, committed; user
  `~/.claude/settings.json` and uncommitted `.claude/settings.local.json` merge
  in), as matcher groups per event, written through the `update-config` skill,
  which owns `settings.json`. A hook reads a JSON event on stdin; exit 2 blocks
  a blockable event (or JSON stdout sets `decision`, `permissionDecision`,
  `updatedInput`, `additionalContext`), exit 0 allows, other codes are
  non-blocking errors. This repo runs eleven hook scripts across six hook
  events: the SessionStart charter (`.claude/hooks/harness-charter.sh`),
  the Write and Edit spec STE gate (`.claude/hooks/spec-ste-gate.sh`), the
  Write and Edit spec-gates protect hook
  (`.claude/hooks/spec-gates-protect.sh`, denies GENERATED paths), the
  Write and Edit spec-gates bridge hook
  (`.claude/hooks/spec-gates-bridge.sh`, verifies generation after a spec
  edit), the PreToolUse peak-hours gate
  (`.claude/hooks/peak-hours-gate.sh`, denies model-backed starts in the
  z.ai peak window), the PreToolUse halt gate
  (`.claude/hooks/halt-gate.sh`), the PreToolUse budget gate
  (`.claude/hooks/budget-gate.sh`, denies dispatches over
  `BUDGET_GATE_CAP_USD`, off by default), the cc-logging hook
  (`.claude/hooks/cc-logging.sh`), and the three agent-memory hooks, all
  wired under `hooks` in `.claude/settings.json`. The
  `handover-telemetry-hook` setup doctor confirms the wiring.

For a hook deliverable:
- Its script is standalone code — Steps 2–3 and the gates apply. Use a
  cross-platform command or the host's shell (PowerShell on Windows here).
  Hooks aren't gated by `permissions.allow`, so no `Bash(...)`/`PowerShell(...)`
  twin is needed.
- Steps 4–5 usually don't apply; say so and skip them.
- Trigger the event and watch the hook fire (and block, if it blocks); a hook
  that never fires is silently useless.
- It runs on every matching event, so budget it: time it on add/change; keep
  frequent hooks lean (stdlib; no heavy imports, network, or large I/O); set a
  `timeout`; track its runtime the way `cc_logging` records its own `hook_ms`
  (Step 14's slow-hook signal).
- VCS hooks (e.g. pre-commit) fire on VCS events, not agent events; the two
  coexist.

## Step 1 — Branch

Never work on the mainline. Sync it, then isolate the change on a type-prefixed
branch — or the VCS's nearest equivalent (bookmark, topic, stream, shelved
changelist): `<feat|fix|test|chore>/<short-task-name>`.

## Step 1.5 — Spec (OpenSpec)

Decide whether the change needs a spec, and say why. It does for new or changed
behavior visible outside one unit (CLI/MCP/API output, pack behavior,
contracts), a new pack or seam (Step 0.5), or a request that needed clarifying
questions. It doesn't for fixes restoring intended behavior,
behavior-preserving refactors, docs, dependency bumps, or harness-only changes.
- Run `/opsx:propose` on the branch and get the user's approval (ExitPlanMode)
  before writing code. `tasks.md` drives Steps 2–8 (tick each task as it
  lands); `design.md` records the plan review and any tournament outcome;
  `adr.md` records the ADR review. Builder check before the proposal PR: one
  fresh agent reads only the change artifacts and asks a builder's questions.
  Sort them into answered (in the artifacts), minor (settle and mark), and
  theirs (one message to the user).
- **Discipline, first merge**: when the artifacts are green
  (`openspec validate <change> --type change --strict`), merge the proposal
  branch to `main` as its own squash-merge PR. Implementation starts only
  after that merge, on a new branch cut from it, in its own worktree when an
  agent drives it. The `openspec-git-discipline` skill owns the gates.
- **Apply follows the merge by default**: the proposal approval authorizes the
  whole delivery. When the proposal PR merges, start `/opsx:apply` on the new
  branch without a second user request. The planning-only boundary in the
  propose workflow yields to this bullet.
- Let specs accrete per capability as changes touch them; don't back-fill.
- No `openspec/` yet? Adopt it first as its own change: install the OpenSpec
  CLI (README's link has instructions — a clean clone does not get it for
  free), run `openspec init`, plus setup registration (Step 8). If
  `tools/project_setup/registry.json` doesn't exist yet either, stand up the
  minimal registry in that same change rather than blocking on a step with no
  prior adopter.

## Step 2 — Standalone code

The core deliverable runs without Claude Code or any LLM.
- Prefer a tool to a prompt. When the work includes computation, data
  processing, or analysis, write the procedure as a versioned tool. Call the
  LLM only for the steps where judgment is necessary: plan review, vision,
  analysis of results, and code writing.
- Keep artifacts that you will use again under version control. Put logs,
  metrics, reports, and scripts in the repository at a stable path. Use `/tmp`
  only for output that no one will read again.
- Placement per Step 0.5, else CLAUDE.md's Layout: application code in
  `backend/` or `frontend/`; tooling in `tools/<task_name>/` (snake_case) with a
  module and CLI (`argparse`, `--json` for machine output, exit 0 on success /
  2 on operational failure).
- Every operational failure (exit 2) names one next action in its
  message. A `--json` failure carries a `remediation` field beside the
  exit code. New and touched tools adopt this rule.
- A new tool names the question it answers, and picks one of six
  shapes: inspect, search-list, trace, compare, workflow,
  observe-capture. A primitive comes before a composed workflow, and
  each interpretation a tool produces gets one owner.
- `tools/` code depends only on `tools/<task_name>/requirements.txt`, never on
  the `mcp` package (wrapper only); application code follows CLAUDE.md's
  backend/frontend dependency setup.
- Non-destructive by default; destructive operations need an explicit flag.
- Run it against reality before moving on — untested code is not done.

## Step 3 — Tests

Per CLAUDE.md's Testing policy, cover every applicable level — **unit
(always)**, contract, functional, e2e — under `tests/`, mirroring the source
area (`tests/access_audit/` for `tools/access_audit/`, `tests/backend/...` for
backend code), and meet the gates.
- The default `pytest` run stays hermetic: externals faked in
  `tests/conftest.py`, no network.
- e2e tests are marked `e2e` and env-var gated — opt-in only.
- A skipped test lane implies no coverage. The pull request body names
  each lane the run skipped.
- Assert on behavior and outputs, not on mocks echoing their configuration.
- Test behavior, not implementation. The test calls the code the way its user
  does and checks the result that user would see. Throw out a test that still
  passes when every function returns nothing.
- Each spec scenario (Step 1.5) gets at least one test.

## Step 4 — Claude tool

Expose the core as an MCP tool (for application features, only when a
Claude-facing capability is genuinely exposed):
- `tools/<task_name>/mcp_server.py` — a thin FastMCP wrapper importing the
  core, with no logic of its own.
- Register it in `.mcp.json`; add the server to `enabledMcpjsonServers` and the
  tool to `permissions.allow` in `.claude/settings.json`, mirroring any
  `Bash(...)` fallback rule with a `PowerShell(...)` twin.

## Step 5 — Claude skill (or agent)

Add `.claude/skills/<task-name>/SKILL.md` (kebab-case directory; `name` =
directory; trigger-rich single-line `description`) covering when to call the
MCP tool, the CLI fallback, and how to read results. Use a subagent definition
only for a long-running autonomous role.

## Step 6 — README.md

What it does, why, exact commands. No aspirational claims; mark gaps TBD.

## Step 7 — CLAUDE.md

Update for new commands, conventions, layout entries, or AI-facing surfaces.
Verify, don't assume.

## Step 8 — Other infra and setup

- Permissions, hooks, ignore-file entries for new artifact types. Check the
  working copy (ignored and untracked files too) for strays such as pip-version
  artifacts; never commit them.
- Anything a clean clone needs (dependency file, system tool, VCS hook,
  environment step, gate tool) is registered in
  `tools/project_setup/registry.json` and reflected in
  `.claude/skills/project-setup/SKILL.md`. A new setup doctor
  (`tools/<name>_setup/<name>_setup.py`) follows the house contract: read-only
  check by default, `--install`, `--json` with an `ok` field, `--repo-root`,
  exit 0/2; the completeness test in `tests/project_setup/` fails until it is
  registered.

## Step 8.5 — Self-improving agent (create or update)

This step runs on every invocation, in fast mode too, and no clause of
the step names a skip. Run it before the test gates of Step 9:

1. Read the agents registry at `tools/helix/agents.json`.
2. Derive the task domain from the task's primary surface, as one
   kebab-case name.
3. Examine the registry for an agent whose domain owns the task.
4. Create the agent when none owns the task. Update the owning agent
   when one exists. The update writes the agent id, the task domain,
   and one outcome record for the invocation.
5. Add one eval case to the owning agent when the task's behavior is
   measurable.
6. Keep the improvement rounds a manual command. The promotion gate
   stays with the operator.

The `self-improving-agent` skill owns the commands and the reading
rules. The registry, the records, and the CLI fall under the normal
tests and gates of Step 9.

## Step 9 — Run tests and gates

```bash
python -m pytest                    # full hermetic suite, must be green
python -m pytest tests/claude_infra # Claude-infra contract tests
```

Run e2e when the task has it and credentials exist
(`<GATE_VAR>=... pytest -m e2e`). Then all three gates: branch coverage (e.g.
`pytest --cov --cov-branch`), the complexity checker, the mutation run — plus
`openspec validate <change>` when Step 1.5 opened one. Nothing proceeds on red.
- A change to code with cleanup, cancellation, or ownership behavior
  lists its lifecycle scenarios: success, cleanup failure, cancellation
  mid-run, and partial completion. Each scenario names the test that
  holds it.

A governed change adds its spec gates here: `python -m dspy_gate lint
<change-id>` (Gate 0), `python -m dspy_gate check-manifest <change-id>` (Gate 1),
and `python -m dspy_gate evals <change-id>` (Gate 3). For a module with
`impl: optimized`, the Gate 2 optimize and certify run lands before Step 10.

## Step 10 — Commit and publish

Conventional Commit subject; body with what and why; the attribution trailer
per CLAUDE.md's Commits convention (the exact one your harness specifies —
never copy a model name from older commits). Each commit says why, what
changed, and how you proved it. Confirm the staged set is exactly
what you intend, then publish the branch (push, shelve, or equivalent).

## Communication rules

These rules govern every comment, pull request body, and review thread
that this pipeline writes to a person. Proposal P5 of
`reports/2026-11-07-issue-103-dsh-superagent-analysis.md` requests the
discipline.

- Give one concrete acknowledgement per request. Write it in the form
  `On it: <object and expected result>`. Name the object and the
  expected result in the line.
- Never give a generic `I will do it` in place of the acknowledgement.
- Stay silent while the work runs. Post no progress comment between
  the acknowledgement and the result.
- After you fix and verify a review thread finding, resolve the thread
  with no comment.
- When you decline a suggestion, give one sentence of reason in its
  own thread.
- Label a draft as unfinished in the pull request title or the body.

The `Pick` step of the `process-issues` skill carries the
acknowledgement for the issue comments.

## Step 11 — Review request

Open a pull request, merge request, or equivalent (e.g. a Gerrit change) against
the mainline: summary, mechanism, file list, a test plan of what actually ran
(commands, observed results, coverage, peak complexity, mutation score), and the
Claude Code attribution line. A governed change attaches the conformance matrix
(`python -m dspy_gate matrix <change-id>`) to the pull request body. No review
platform? Run Step 12 on the local diff and record its outcome in the
integration commit.

## Step 12 — Adversarial review, then fix

- Multi-agent review of the diff (Workflow tool or the `adversarial-reviewer` agent when available, `/code-review` otherwise): correctness, config/infra validity, the guarantees the code claims
  (standalone, non-destructive, hermetic tests), doc-vs-code consistency, spec
  conformance (every scenario tested, nothing beyond the delta), the gates, and
  entropy (every new component justified by the ASIT pass). Verify each raw
  finding with independent skeptics before accepting it. The model-selection
  rule of the inner loop applies to every review dispatch.
- Fix every confirmed finding. Skip rejected taste-only ones. For each
  finding: verify it against the code before you implement it. Answer a
  wrong finding with technical reasons. No performative agreement. Clarify
  every unclear item before you fix any item. Reply in the review thread,
  not as a top-level comment. Re-run the suite
  and gates, including former survivors to prove them killed, then commit and
  publish the fixes before merging.
- Check the working copy for residue; restore any file a review agent touched.

## Step 13 — Merge and clean up

If Step 1.5 opened a change, archive it after the implementation merge. Run
`/opsx:archive` on a small archive branch (`chore/archive-<change>`), then
merge that branch as its own squash-merge PR, so the mainline gets code and
specs together. A governed change runs the Gate 4 freeze step
(`python -m dspy_gate freeze <change-id>`) inside the archive, so the frozen
suites and thresholds land beside the capability before the archive PR merges.
The `openspec-git-discipline` skill owns the gate: archive
runs on `main` only after the implementation merge is in. Merge through the
review platform (or integrate locally if there is none), squashing where the
project allows, subject `<type>: <summary> (<review ref>)`. Delete the branch locally and
remotely, then resync the mainline and prune stale remote references. The
`residue-scan` skill gives the scan that names any branch or worktree a
finished run left behind. Deleting
a merged branch and its worktree is cleanup, not destruction. Destroy other
work only after the user types discard. Remove only worktrees this pipeline
created. On a removal refusal, show the user the file list first and never
force. Leave worktrees other tools created in place. Verify: request
merged, only the mainline remains, suite and gates pass on the merged mainline,
the shipped command or tool still runs. When the run produces logs, metrics, or
observations that later work can use, open a handover issue. Use the `handover`
template at `.github/ISSUE_TEMPLATE/handover.md` after the merge. Build the
Telemetry section with the handover-telemetry tool (the `handover-telemetry`
skill gives the commands), and paste its redacted block into the issue. The
block is mandatory in every handover issue. Remove
secrets before you put artifacts in the issue. Report what was built, what
review found, gate results, and anything the user should know (new
dependencies, deliberate follow-ups). A handover issue stays open until its
follow-ups land, and it is opened at the archive merge, never deferred past
it. If a stray command closes one, reopen and pin it instead of opening a
replacement, and link the reopened issue from the follow-up that mentions it.

## Step 14 — Close the loop

Each run is one turn of a loop that improves the harness (Claude Code, skills,
tools, hooks, permissions) from a mechanical signal (logs) and a narrative one
(reflection). The `cc-logging` hook and the `handover_telemetry` CLI are
shipped (Step 13 and the `handover-telemetry` skill). No log-analysis tool or
reflection skill is adopted in this repo yet. Treat the Analyse and Reflect
sub-steps below as the target design. Skip each one
until its tooling exists, and adopt it via Step 8, as its own change, before
relying on it. The write-back clause of Reflect is the one exemption: it
ships with this pipeline, and Reflect itself stays skipped until its
tooling exists.
- **Log** — shipped: the cc-logging hook records every tool call, boundary,
  and permission event to a local, uncommitted log at `.cc_logging/`. The
  hook always exits 0 and redacts secrets at write time, so it cannot break a
  session or leak one. The `handover-telemetry-hook` setup doctor confirms
  the wiring. The `handover_telemetry` CLI reads the log plus the session
  transcripts.
- **Analyse** — when a pattern is worth chasing (not every change) and a log
  analysis tool exists, run it. Rank permission-friction (prompted or denied
  calls), recurring-error, repeated-command (work a helper or hook could
  absorb), and slow-hook signals.
- **Handover** — the `handover` issues hold observations from earlier runs.
  Read them on GitHub when a pattern is worth chasing. This sub-step uses only
  `gh`, so it works now.
- **Reflect** — shipped first, the write-back: when the run exercised the
  rule of a cited lesson and confirmed or refuted it, append the attempt
  (date, session, trigger, prediction, observation, setting, verdict) to
  that lesson's ledger. Open a new lesson only for a new problem. Then,
  after a substantial delivery, if a reflection skill exists, run it for
  what counts miss: an undocumented convention, a fix that took several
  attempts, a misleading CLAUDE.md claim, a tournament winner that did not
  hold. Shared lessons → this pipeline (committed), local → memory,
  mechanical → the analysis. Act once the same friction recurs (~3+
  reflections). Lessons pay off only when consulted (inner-loop step 2).
- **Improve** — feed findings back through this pipeline, placed via Steps
  0.5/0.6 and solved ASIT-first (extend an existing skill, hook, or rule before
  adding one): permission-friction → scoped allow-rule (+ PowerShell twin) or a
  hook via `update-config`. Recurring-error → a fix or guarding hook.
  Repeated-command → helper, skill, or hook. Slow-hook → trim it (fewer imports,
  less I/O), move work off the hot path, or drop it. Ship with a feature's
  rigor — the value is in acting on findings, not collecting logs.