# intent-driven-harness Specification

## Purpose
The intent-driven harness carries the OpenSpec schema, the ported skills and agents, and the charter and gate hooks. The delivery discipline takes one change from proposal to merged archive.

## Requirements

### Requirement: The harness resolves the intent-driven schema
The harness SHALL carry the `intent-driven` schema as project-local files under `openspec/schemas/intent-driven/` and SHALL resolve it as the active schema in `openspec/config.yaml`. The schema SHALL define the five artifacts proposal, specs, design, adr, and tasks with their templates.

#### Scenario: Schema validates
- **WHEN** the command `openspec schema validate intent-driven` runs at the repository root on a clone with the openspec CLI installed. The schema commands use the working directory as the project root
- **THEN** the command reports a valid schema and exits 0

#### Scenario: Config names the schema
- **WHEN** a reader opens `openspec/config.yaml`
- **THEN** the first line sets `schema: intent-driven`

### Requirement: The harness ships the four review and build subagents
The harness SHALL carry `adversarial-author`, `adversarial-reviewer`, `senior-dev`, and `senior-qa` as Claude Code subagents under `.claude/agents/`, ported from the pinned template commit with provenance metadata.

#### Scenario: Agents resolve
- **WHEN** the harness lists `.claude/agents/`
- **THEN** the four agent files exist and each carries a non-empty name that matches its file name

### Requirement: The harness ships the eleven ported skills
The harness SHALL carry the eleven ported skills under `.claude/skills/`, each with a `SKILL.md` that carries provenance metadata for the pinned template commit.

#### Scenario: Enabled rules resolve to skills
- **WHEN** the harness reads each uncommented `Must use <name> skill` line in `openspec/config.yaml`
- **THEN** a directory named `<name>` exists under `.claude/skills/`

#### Scenario: The spec-as-source layer stays disabled
- **WHEN** a reader scans the rules in `openspec/config.yaml` for `spec-as-source`
- **THEN** every occurrence sits in a commented line

### Requirement: Changes cross main between lifecycle phases
The harness SHALL enforce the two-merge discipline: proposal artifacts merge to the mainline before apply starts. Implementation merges before archive runs. Archive runs on the mainline. The `feature-pipeline` skill and CLAUDE.md SHALL document the gates.

#### Scenario: Pipeline states both gates
- **WHEN** a reader scans the `feature-pipeline` skill and CLAUDE.md for the discipline
- **THEN** the proposal-before-apply gate and the merge-before-archive gate appear in both files

### Requirement: Durable decisions live in immutable ADR records
The harness SHALL keep accepted ADRs in `adr/NNNN-kebab-title.md` at the repo root. An accepted record SHALL carry a `Status:` field and SHALL change only through a new record whose `Supersedes:` field names it.

#### Scenario: Seed records exist
- **WHEN** a reader lists `adr/`
- **THEN** records `0001-add-intent-driven-harness.md` and `0002-claude-code-single-harness.md` exist with accepted status and no `Supersedes:` field

### Requirement: The glossary seeds live where the glossary skill reads
The harness SHALL seed `glossary/business.md` and `glossary/technical.md` at the repo root with the process and harness terms the glossary skill reads.

#### Scenario: Seed files resolve
- **WHEN** a reader lists `glossary/`
- **THEN** `business.md` and `technical.md` exist and name the seeded terms

### Requirement: The harness wires the charter hook
The harness SHALL carry a `hooks` object in `.claude/settings.json` with a `SessionStart` group whose matcher is `startup|clear|compact` and whose command runs `.claude/hooks/harness-charter.sh`. The hook entry SHALL set `timeout` to a positive value and SHALL NOT set `async` to true. The sources `resume` and `fork` SHALL stay unmatched, because those sessions replay context that already includes the charter.

#### Scenario: The settings wire the hook
- **WHEN** a reader opens `.claude/settings.json`
- **THEN** a `hooks.SessionStart` group matches `startup|clear|compact`
- **AND** the hook entry names the script path, keeps `async` false or absent, and sets `timeout`
- **AND** the key `outputStyle` is unchanged
- **AND** the keys `enabledMcpjsonServers` and `permissions` hold the zai-routing-audit entries and the dspy-gate entries

### Requirement: The charter script emits the charter and never fails a session
The script `.claude/hooks/harness-charter.sh` SHALL read `.claude/hooks/charter.md` and SHALL emit exactly one JSON object of the form `{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": <charter text>}}` on a session-start event. The script SHALL exit 0 on every outcome. A missing or unreadable charter file SHALL still exit 0 with a one-line fallback context.

#### Scenario: A session start emits the charter
- **WHEN** the script receives a session-start JSON event on standard input
- **THEN** it prints one JSON object whose `hookSpecificOutput.hookEventName` is `SessionStart` and whose `additionalContext` carries the charter text
- **AND** it exits 0

#### Scenario: A missing charter degrades to a fallback
- **WHEN** the script runs and `.claude/hooks/charter.md` does not exist
- **THEN** it prints a one-line fallback context
- **AND** it exits 0

### Requirement: The harness ships the three adoption skills
The harness SHALL carry `systematic-debugging`, `verification-before-completion`, and `writing-skills` under `.claude/skills/`. Each `SKILL.md` SHALL start its `description` with `Use when` and SHALL carry provenance metadata that names `obra/superpowers`, the pinned upstream commit, and the MIT license.

#### Scenario: The adoption skills resolve
- **WHEN** a reader lists `.claude/skills/`
- **THEN** the three directories exist, each with a `SKILL.md` whose `name` matches its directory and whose provenance names the upstream source

### Requirement: The pipeline governs review reception and model selection
The `feature-pipeline` skill SHALL carry rules for receiving review findings: verify before fix, reasoned pushback, no performative agreement, and clarify before fix. The skill SHALL carry a model-selection rule for agent dispatch and the final review. The skill SHALL carry a dispatch checklist. Every agent brief carries the task verbatim, the state, the rejected options, the file pointers, the expected output shape, and one narrow retrieval command.

#### Scenario: A reader finds the review and model rules
- **WHEN** a reader scans the `feature-pipeline` skill
- **THEN** the review-reception and model-selection rules are present
- **AND** the dispatch checklist is present

### Requirement: The pipeline governs the branch finish and the proposal flow
The `feature-pipeline` skill SHALL carry a discard contract that destroys work only after an explicit user confirmation. The skill SHALL carry worktree provenance cleanup rules. The skill SHALL carry a builder check in the proposal flow. The skill SHALL NOT state that the repo has no hooks after this change lands.

#### Scenario: A reader finds the finish and proposal rules
- **WHEN** a reader scans the `feature-pipeline` skill
- **THEN** the discard-contract, worktree-provenance, and builder-check rules are present

#### Scenario: The stale hooks claim is gone
- **WHEN** a reader scans the `feature-pipeline` skill for a statement that the repo has no hooks
- **THEN** no such statement remains

### Requirement: The pipeline governs the long-run state
The `feature-pipeline` skill SHALL carry a ledger rule: a run that
crosses several steps starts a `plan_exec` ledger and appends one
entry at each step boundary. The skill SHALL carry a selective-reading
rule: a task with a long input saves the input to a file and reads it
with targeted, bounded reads, and never pastes whole documents into
the conversation.

#### Scenario: A reader finds the long-run rules
- **WHEN** a reader scans the `feature-pipeline` skill
- **THEN** the ledger rule and the selective-reading rule are present

### Requirement: The adoption decision sits in an accepted ADR
The record `adr/0003-adopt-superpowers-execution-mechanics.md` SHALL exist with accepted status and no `Supersedes:` line, in the house record format of `adr/0001`.

#### Scenario: The record resolves
- **WHEN** a reader opens `adr/0003-adopt-superpowers-execution-mechanics.md`
- **THEN** it carries an accepted status line and no `Supersedes:` line

### Requirement: The root suite runs in CI
A CI workflow SHALL run the root test suite and the `plan_exec` and `spec_ste_check` lint gates on its pull requests. The workflow SHALL NOT run for changes in `fde/**` or `llm_ops/**` alone. The workflow SHALL run the suite through the registered repository venv interpreter. The workflow SHALL enforce branch coverage of `plan_exec`, `spec_ste_check`, and `handover_telemetry` at a 100 percent floor.

#### Scenario: A pull request triggers the suite
- **WHEN** a pull request changes a file under `tests/`, `tools/`, or `.claude/`
- **THEN** the tests workflow runs the root suite and the coverage and lint gates for all three tools

### Requirement: The harness wires the spec STE hook
The harness SHALL carry a `PreToolUse` group in the `hooks` object of `.claude/settings.json`. The group SHALL match the `Write` and `Edit` tools and SHALL run `.claude/hooks/spec-ste-gate.sh`. The hook entry SHALL set `timeout` to a positive value and SHALL NOT set `async` to true. The key `outputStyle` SHALL stay unchanged. The keys `enabledMcpjsonServers` and `permissions` SHALL hold the zai-routing-audit entries and the dspy-gate entries.

#### Scenario: The settings wire the STE hook
- **WHEN** a reader opens `.claude/settings.json`
- **THEN** a `hooks.PreToolUse` group matches `Write|Edit`, names the script path, sets `timeout`, and keeps `async` false or absent
- **AND** the key `outputStyle` stays unchanged
- **AND** the keys `enabledMcpjsonServers` and `permissions` hold the zai-routing-audit entries and the dspy-gate entries

### Requirement: The harness wires the cc-logging hook
The harness SHALL carry hook groups in the `hooks` object of `.claude/settings.json` for the PreToolUse, PostToolUse, PermissionRequest, SessionStart, SessionEnd, and Stop events. Each new group SHALL run `.claude/hooks/cc-logging.sh`. Each new hook entry SHALL set `timeout` to a positive value and SHALL NOT set `async` to true. The charter group and the spec STE group SHALL stay unchanged. The `.gitignore` file SHALL name the `.cc_logging/` log directory.

#### Scenario: The settings wire the logging hook
- **WHEN** a reader opens `.claude/settings.json`
- **THEN** the six new event groups name the shim path, set `timeout`, and keep `async` false or absent
- **AND** the charter group and the spec STE group stay unchanged

#### Scenario: The log stays uncommitted
- **WHEN** a reader opens `.gitignore`
- **THEN** the file names the `.cc_logging/` directory

### Requirement: The pipeline mandates the telemetry block in handover issues
The `feature-pipeline` skill SHALL carry a Step 13 rule for the telemetry block. The rule tells the agent to build the block with the telemetry CLI and to add it to every handover issue. The template `.github/ISSUE_TEMPLATE/handover.md` SHALL carry a Telemetry section that holds the tool output blocks, and SHALL keep the Task, Logs, Metrics, Observations, and Follow-ups sections.

#### Scenario: A reader finds the Step 13 rule
- **WHEN** a reader scans the `feature-pipeline` skill
- **THEN** the Step 13 handover text names the telemetry CLI and the telemetry block

#### Scenario: The template carries the section
- **WHEN** a reader opens the handover template
- **THEN** a Telemetry section exists next to the five original sections

### Requirement: The pipeline names the shipped logging tooling in Step 14
The `feature-pipeline` skill SHALL name the logging hook and the telemetry CLI as shipped tooling in the Step 14 Log sub-step. The skill SHALL NOT carry the target-design language for the logging surface.

#### Scenario: The Log sub-step names the shipped tooling
- **WHEN** a reader scans the Step 14 text of the `feature-pipeline` skill
- **THEN** the Log sub-step names the hook and the CLI
- **AND** no sentence says that the logging tooling does not exist

### Requirement: The change template carries the gate artifacts
The intent-driven schema SHALL list `gates.yaml` and `rubrics/` as change artifacts. The schema directory SHALL carry a `gates.yaml` template and a rubric template. The proposal and specs instructions SHALL name the two artifacts.

#### Scenario: The schema lists the gate artifacts
- **WHEN** a reader opens `openspec/schemas/intent-driven/schema.yaml`
- **THEN** the artifact list carries `gates.yaml` and `rubrics/`
- **AND** the templates directory carries the `gates.yaml` template

### Requirement: The harness wires the protect hook
The harness SHALL carry a `PreToolUse` group that runs `.claude/hooks/spec-gates-protect.sh` for the `Write` and `Edit` tools. The protect hook SHALL deny a write to a GENERATED path with a decision JSON. The hook entry SHALL set `timeout` to a positive value and SHALL NOT set `async` to true.

#### Scenario: The settings wire the protect hook
- **WHEN** a reader opens `.claude/settings.json`
- **THEN** a `hooks.PreToolUse` group runs `.claude/hooks/spec-gates-protect.sh` with a positive `timeout` and no `async` true

#### Scenario: The protect hook denies a generated path
- **WHEN** the protect hook receives a Write event for a GENERATED path
- **THEN** the hook prints a deny decision JSON and exits 0 with the deny decision recorded

### Requirement: The harness wires the bridge hook
The harness SHALL carry a `PostToolUse` group that runs `.claude/hooks/spec-gates-bridge.sh` for the `Write` and `Edit` tools. The bridge hook SHALL run the bridge verifier on an edit under `openspec/changes/**/specs/**`. The hook entry SHALL set `timeout` to a positive value and SHALL NOT set `async` to true.

#### Scenario: The bridge hook verifies a spec edit
- **WHEN** the bridge hook receives an Edit event for a file under `openspec/changes/<id>/specs/`
- **THEN** the hook runs the bridge verifier for that change and reports the result as context

### Requirement: The feature-pipeline skill carries the gate steps
The `feature-pipeline` skill SHALL name the dspy-gate tool and carry the gate steps in the delivery flow. Gate 0 sits in the proposal flow, and the regeneration rule follows a spec edit. Gates 1 and 3 sit in the test and gates step. Gate 2 covers a module with impl optimized. Gate 4 lands in the archive step, Gate 5 on a model pin change, and the matrix on the review request.

#### Scenario: A reader finds the gate steps
- **WHEN** a reader scans the `feature-pipeline` skill
- **THEN** the text names all six gates with their step placement and the regeneration rule

### Requirement: The gate-status MCP server registers in the harness
The file `.mcp.json` SHALL carry a `dspy-gate` server entry that runs the tool venv interpreter on the MCP wrapper module. The `enabledMcpjsonServers` key SHALL name `dspy-gate`. The `permissions.allow` list SHALL carry the `mcp__dspy-gate` rule.

#### Scenario: The registration resolves
- **WHEN** a reader opens `.mcp.json` and `.claude/settings.json`
- **THEN** the server entry, the enabled server name, and the permission rule all name dspy-gate

### Requirement: The pipeline maintains the self-improving agents
The `feature-pipeline` skill SHALL carry step 8.5 before the test gates.
Every invocation SHALL examine the agents registry at
`tools/helix/agents.json`. When no agent owns the task, the run SHALL create
one. When one agent owns the task, the run SHALL update it. The update SHALL
write the agent id, the task domain, and one outcome record for the
invocation. The step SHALL run in fast mode too. No clause of the step SHALL
name a skip.

#### Scenario: A task without an owner creates an agent
- **GIVEN** a registry that holds no agent for the task domain
- **WHEN** an invocation runs step 8.5 for its task
- **THEN** the registry holds a new agent id with the task domain
- **AND** the outcome record for the invocation exists under `reports/helix/`

#### Scenario: A task with an owner updates it
- **GIVEN** a registry that holds one agent for the task domain
- **WHEN** an invocation runs step 8.5 for its task
- **THEN** the owning agent gains the outcome record
- **AND** the registry keeps the agent id and the domain

#### Scenario: Fast mode keeps the step
- **GIVEN** a `fast:` invocation
- **WHEN** the run reaches step 8.5
- **THEN** the step runs too

#### Scenario: No clause names a skip
- **WHEN** a reader examines the step text for a skip clause
- **THEN** the step text carries no skip wording
