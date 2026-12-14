# A Personal Lab of Art Koval

## Peak hours

Do not start tasks in the z.ai peak hours. The peak hours are Monday to Friday, 14:00 to 18:00 Singapore Standard Time (UTC+8). The static gate at `.claude/hooks/peak-hours-gate.sh` denies the blocked model-backed calls in this period. The `peak-hours-gate` skill and `tools/peak_hours_gate` give the commands. Set `ZAI_PEAK_HOURS_OVERRIDE=1` in the session environment only for an emergency.

## Communication Style

Write messages, reports, code comments, commit messages, and documentation in ASD-STE100 Simplified Technical English (STE), Issue 9. Do not use STE rules for code, commands, paths, identifiers, error messages, quoted text, or names. If the user tells you to use a different style for content, use that style. Use approved STE words, technical nouns, and technical verbs, each with one meaning and one part of speech. Write "do" (not "perform"), "use" (not "utilize"), "make sure" (not "ensure"), "give" (not "provide"), and "examine" (not "check"). Use the active voice. Do not use perfect tenses, progressive tenses, phrasal verbs, contractions, or semicolons. Use "-ing" forms only in technical nouns. Write one topic in each sentence. Use a maximum of 20 words in a procedural sentence and 25 words in a descriptive sentence. Do not write multi-word nouns of more than three words. In procedures, write each step as one imperative instruction, with the condition first. The ASD-STE100 output style at .claude/output_styles/asd-ste100.md has the full rules.

## Workflow
- Every repository change goes through the `feature-pipeline` skill; questions that change nothing don't.
- Change discipline: the proposal PR merges to `main` before implementation starts. The implementation PR merges before the archive PR. The `openspec-git-discipline` skill owns the gates. Durable decisions go to `adr/NNNN-kebab-title.md`. An accepted ADR changes only through a superseding ADR.
- VCS: Git on GitHub. Mainline is `main`; review via pull requests (`gh`); squash-merge, then delete the branch.
- Fast mode: the `fast:` prefix in a feature-pipeline invocation runs the prototype flow. A `fast:` prefix run opens the debt issue instead of the handover issue.
- Gate integrity: a pull request whose diff touches, edits, or deletes a protected gate path fails the guard test in `tests/claude_infra/test_gate_integrity.py`. The protected set lives in that file and covers the hooks, the settings wiring, the gate tools, the workflows, the conftest files, and the guard with its pin test. When the operator accepts the gate change, the pull request body carries the line `gate-integrity: acknowledged`. The operator merge is the acknowledgment. A push straight to `main` skips the guard.
- Worktrees: when an agent or a team of agents works on a feature branch, it must make its own worktree and work in that worktree. In Claude Code, use the `EnterWorktree` tool. Outside Claude Code, use `git worktree add`.

## Working rules
- Build a tool first. When a task includes computation, data processing, or analysis, write a script that does the work without an LLM. Call the LLM only for the steps where judgment is necessary: plan review, vision, analysis of results, and code writing.
- Keep reusable artifacts under version control. Put logs, metrics, scripts, and reports in the repository at a stable path. Reports go in `reports/`. Do not put them in `/tmp` or another scratch location. A scratch file is only for output that no one will read again.
- Every finding in a report or a handover issue carries a confidence of observed, derived, or inferred. A limitation goes in a limitations list, not in the finding text. An open unknown goes in a list with a status and a next probe.
- The measurement bar: a harness or prompt change reports score, cost,
  and runtime with per-round spread, and changes one harness component at
  a time (ADR 0023).
- Open a handover issue after you solve a task. When the run produces logs, metrics, or observations that later work can use, open a handover issue. Use the `handover` issue template on GitHub after the merge. Remove secrets before you put artifacts in the issue.

## Specs
- Behavior specs: `openspec/specs/` (source of truth). In-flight changes: `openspec/changes/`. Active schema: `intent-driven` (`openspec/schemas/intent-driven/`).
- Spec text follows the mechanical ASD-STE100 rule set (ADR 0004). The gate is `tools/spec_ste_check`: a pytest test fails the suite on an error, and the `.claude/hooks/spec-ste-gate.sh` hook blocks a non-STE write.
- Harness surfaces: skills in `.claude/skills/`, agents in `.claude/agents/` (ported from the intent-driven template at `b5bda460a2180a55fc508fdedc4ef058d95355db`), and the `library-uow` slash command in `.claude/commands/`, which drives one unit of work of the library domain change end to end. The charter hook `.claude/hooks/harness-charter.sh` injects the harness charter at every session start, clear, and compaction (wired under `hooks` in `.claude/settings.json`). The cc-logging hook `.claude/hooks/cc-logging.sh` records session events to `.cc_logging/` on the same wiring. The peak-hours gate `.claude/hooks/peak-hours-gate.sh` denies model-backed starts in the z.ai peak window on the same wiring. The budget gate `.claude/hooks/budget-gate.sh` denies dispatches at or over `BUDGET_GATE_CAP_USD` on the same wiring. The gate is off by default, and it prices sessions through `tools/budget_gate` over the handover-telemetry pricing. The halt gate `.claude/hooks/halt-gate.sh` denies matched calls while a `.claude/halt` file exists in the session root or in the primary checkout behind a worktree. The file's first line is the reason. Glossary terms: `glossary/`. Upstream template: `github.com/intent-driven-dev/intent-driven-template`.

- To make an OpenSpec change, run `/opsx:propose`. To build it, run `/opsx:apply`. To archive it, run `/opsx:archive`.
- Spec gates: the `dspy-gate` tool governs the capabilities the harness registry declares. Every scenario carries a surface tag, and every THEN parses into an assertion or carries a `[judge]` tag with a rubric. After a spec edit, regenerate through the bridge before implementing code. The change template carries `gates.yaml` and `rubrics/` as reviewed artifacts. Never hand-edit a GENERATED path; the protect hook denies it. The feature-pipeline skill owns the gate placement.

## Setup
- A clean clone must have the units in `tools/project_setup/registry.json`. The `project-setup` skill examines them and installs each unit that the clone does not have. The registry doctor at `tools/project_setup_setup/` validates the registry and reports the plan.
- If a change adds an item that a clean clone must have, add a unit to the registry.

## Projects
- `crm`: a CRM engine with domain packs at `crm/domains/`, ported from `github.com/ed-donner/undercover` one milestone at a time. The packs are `insurance`, `helpdesk`, `opsdemo`, `library` (the Northgate Public Library loan desk, added for the library assignment in issue 1), `garage` (AutoFix Vehicle Repair, ported from `github.com/ArtemKoval/operator-copilot`), and `supplychain` (Harborline Outfitters, the fulfillment funnel pack ported from `github.com/ed-donner/accountable`); `CRM_DOMAIN` names the active pack. The README at `crm/README.md` and the `crm-app` skill give the commands. The port tool at `crm/port/port.py` ports the next milestones. Its venv runs its suite from `crm/`: `crm/.venv/bin/python -m pytest`.
- `llm_ops/eval`: a DeepEval script that uses a local apfel server as the judge. It runs in a devcontainer. The README at `llm_ops/eval/README.md` and the `apfel-eval` skill give the commands.
- `fde`: an Electron chat desktop app for OpenRouter with an embedded Python backend. The README at `fde/README.md` and the `fde-app` skill give the commands.
- `tools/zai_routing_audit`: a stdlib CLI that audits the z.ai GLM model routing behind Claude Code. The README at `tools/zai_routing_audit/README.md` and the `zai-routing-audit` skill give the commands. Its venv interpreter runs the root test suite: `tools/zai_routing_audit/.venv/bin/python -m pytest`.
- `tools/session_statusline`: a stdlib CLI that renders the Claude Code status line for the session. The line carries the model, the z.ai-mapped effort, the z.ai limit percentages, the cache rate, the token totals in millions, and the UTC time. The README at `tools/session_statusline/README.md` gives the commands. The doctor at `tools/session_statusline_setup/` owns the wiring.
- `tools/negative_instruction_audit`: a stdlib CLI that inventories the prohibitive instructions in the harness text and classifies each against the guard-test pins. The README at `tools/negative_instruction_audit/README.md` gives the commands. Its gates run with the shared zai venv interpreter.
- `tools/devcontainer_init`: a stdlib CLI that scaffolds a devcontainer with the latest Ubuntu LTS, git, node, and uv configured for VS Code. The README at `tools/devcontainer_init/README.md` and the `devcontainer-init` skill give the commands. Its e2e build check runs only with `DEVCONTAINER_INIT_E2E=1` and a running Docker daemon.
- `tools/plan_exec`: a stdlib CLI that extracts task briefs, packages review diffs, and keeps append-only execution ledgers for long apply runs. The README at `tools/plan_exec/README.md` and the plan_exec section of the `openspec-apply-change` skill give the commands. Its gates run with the shared zai venv interpreter.
- `tools/spec_ste_check`: a stdlib CLI that enforces the mechanical ASD-STE100 rules on spec text. The README at `tools/spec_ste_check/README.md` and the `spec-ste-check` skill give the commands. Its gates run with the shared zai venv interpreter.
- `tools/spec_mining`: an opt-in, read-only stdlib CLI that mines the repository for retroactive OpenSpec coverage. One run writes `reports/spec_mining/<UTC-date>/` with the tree scan, the archive drift scan, the commit ranking, and seed proposal scaffolds outside `openspec/changes/`. The `spec-mining` skill owns the seed-to-propose flow. The README at `tools/spec_mining/README.md` gives the commands. Its gates run with the shared zai venv interpreter.
- `tools/dspy_gate`: the spec-governed gate system from issue 77. The bridge compiles governed change scenarios into the eval manifest, datasets, and generated Tier-A tests; six gates run from proposal to archive; the harness registry is the opt-in contract; the nightly loop learns behind the freeze. Model pins sit in `tools/dspy_gate/gates.yaml` with glm-5.3-flash on every text role. The README at `tools/dspy_gate/README.md` and the `dspy-gate` skill give the commands. Its gates run with the shared zai venv interpreter.
- `tools/handover_telemetry`: a stdlib CLI and session hook that turn one coding-agent run into a redacted telemetry block for handover issues. The README at `tools/handover_telemetry/README.md` and the `handover-telemetry` skill give the commands. Its gates run with the shared zai venv interpreter. Step 13 of the `feature-pipeline` skill mandates the telemetry block in every handover issue.
- `tools/crapper`, `tools/dryer`, `tools/mutator`: vendored gate tools from `unclebob` (0BSD, pinned commits, owned code). They are the default quality gates for new Python changes: CRAP at 10 or less, duplication with no pair at or above 0.8, and mutation with no survivors. The READMEs in each directory and the `ub-mode` skill give the commands. The Quality gates section of the `feature-pipeline` skill owns the gate contract. The e2e smoke runs only with `UB_TOOLS_E2E=1` and built venvs.
- `tools/sec_scan`: a stdlib CLI that scans the working tree, the git history, and, with `--diff REF`, the lines one diff adds. The `secret-scan` workflow runs the diff scan on every pull request. Operator literal secrets travel through the `SECRET_SCAN_LITERALS` repository secret, and the findings show a hash prefix, never the value. The `sec-scan` skill gives the commands.
- `tools/dead_export_scan`: a stdlib CLI that runs vulture over the owned tools and reports dead code. Opt-in: no pipeline step runs it, and a later change promotes it to a gate on the first run's evidence. The `dead-export-scan` skill gives the commands. Its gates run with the shared zai venv interpreter.
- `tools/knights_notebook_run`: a bash recipe that runs the knights-and-knaves notebook in the fde devcontainer. The README at `tools/knights_notebook_run/README.md` gives the commands. The runner writes the executed copy next to the source in `notebooks/`.
- `tools/peak_hours_gate`: a stdlib CLI and PreToolUse hook that deny model-backed starts in the z.ai peak window (Monday to Friday, 14:00 to 18:00 SGT). The README at `tools/peak_hours_gate/README.md` and the `peak-hours-gate` skill give the commands. Its gates run with the shared zai venv interpreter.
- `tools/budget_gate`: a stdlib CLI and PreToolUse hook that deny dispatches when the session spend sits at or over `BUDGET_GATE_CAP_USD`, priced through the handover-telemetry pricing. Off by default. The README at `tools/budget_gate/README.md` gives the commands. Its gates run with the shared zai venv interpreter.
- `tools/process_issues`: a stdlib CLI that scans the open GitHub issues and classifies each one into a loop state for the process-issues loop. The README at `tools/process_issues/README.md` and the `process-issues` skill give the commands. Its gates run with the shared zai venv interpreter.
- `tools/residue_scan`: a stdlib CLI that names the branches and worktrees a finished pipeline left behind, and deletes them behind an explicit `prune` subcommand. A merged or empty typed branch is residue; an open pull request keeps the branch in flight. The README at `tools/residue_scan/README.md` and the `residue-scan` skill give the commands. Its gates run with the shared zai venv interpreter. The cleanup step of the `feature-pipeline` skill names the scan.
- `tools/saturation_pass`: a stdlib CLI that runs the vendored mutator over the owned tools and holds the per-module saturation ratchet against the committed store at `reports/saturation/scores.json`. A weekly workflow enforces outside pull requests and never writes the store. The README at `tools/saturation_pass/README.md` and the `saturation-run` skill give the commands.
- `tools/slidecast`: a stdlib CLI that renders one narrated video from one JSON deck, through edge-tts and ffmpeg. The README at `tools/slidecast/README.md` gives the commands. It rendered the four assignment videos at `docs/videos/`.
- `notebooks`: standalone teaching notebooks. Tests in `tests/notebooks/` read each notebook as JSON and run its cells against stubs. They use the standard library only. Notebooks that go to a public course repo must pass that repo's checklist: cleared outputs, no secrets, no emojis.
- `devops/chaos/ssh`: an ssh failure teaching area with one devcontainer that arms one fault at a time and a stdlib tutor CLI (`python3 -m chaos_ssh` from `devops/chaos/ssh/tutor/`). The README at `devops/chaos/ssh/README.md` gives the commands, the safety rules, and the ports. The e2e lane runs only with `DEVOPS_CHAOS_SSH_E2E=1` and a docker daemon. Its gates run with the shared zai venv interpreter.
- `tools/helix`: the vendored Helix self-improving agent framework from `github.com/cxbxmxcx/self-improving-agents` (Apache-2.0, pinned; provenance and the cut list in `tools/helix/VENDOR.md`), with the lab-owned `helix_lab` CLI, the agents registry at `tools/helix/agents.json`, and the per-agent assets under `tools/helix/lab_agents/`. Every feature-pipeline invocation creates or updates the owning agent (step 8.5); the `self-improving-agent` skill gives the decision rule and the commands. Round summaries and promotion records land under `reports/helix/<agent>/`. The vendor smoke lane runs only with `HELIX_VENDOR_E2E=1`. The venv comes from the `helix-venv` setup unit. The owned files (`helix_lab.py`, `tools/helix_setup/`) run the quality gates; the vendor copies stay byte-identical and gate-free (ADR 0024).

## Agent Memory

The `agent-memory` skill (`.claude/skills/agent-memory/SKILL.md`) owns
cross-session, cross-repo memory over GitHub Issues. At session start, check
the connection once:

- If `~/.config/memory-kit.conf` holds a valid `MEMORY_REPO`, treat memory as
  connected. Recheck repo access with one cheap read only when a memory
  operation is about to run.
- If the file is missing or ambiguous, propose connecting — trigger the
  skill's setup / first-run procedure once, then continue the session.

Read-only memory requests never start the write cycle (see the skill).
The SessionStart hook `.claude/hooks/agent-memory-session-start.sh`
auto-injects the cached slice at startup (startup/resume/clear/compact) and
nudges regeneration when the cache is older than 12 hours; without a valid
config it stays silent. The SessionEnd hook
`.claude/hooks/agent-memory-session-end.sh` drops a pending marker when a
session dies without a memory summary; the next session start lists it, and
that agent distills the transcript into its thread and deletes the marker.
The PostToolUse hook `.claude/hooks/agent-memory-task-complete.sh` fires on
merge commands and nudges the agent to close the loop itself (Mode 3:
summary, lessons, cache) at every task completion — the operator never
types memory updates by hand.

