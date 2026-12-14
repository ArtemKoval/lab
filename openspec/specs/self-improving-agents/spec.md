# self-improving-agents Specification

## Purpose

The self-improving-agents capability brings the Helix framework into the lab
and gives every feature-pipeline run a measured record of the agent that owns
its task. The vendor copies stay byte-identical to the upstream pin. A thin
lab-owned CLI drives the copies over an agents registry. Rounds record
candidates, and a human command records each promotion. The default lane is
hermetic, the live lane is opt-in, and the upstream suite runs behind one
gate variable.

## Requirements

### Requirement: The vendor copies carry the upstream provenance
The tree `tools/helix/` SHALL hold four copies of the upstream pin
`16283a8455683b297b0904457466ec1ce8f84c98`: `helix/`, `helix_web/`,
`agents/`, and `upstream_tests/`. Each copy SHALL stay byte-identical to the
pin. `VENDOR.md` SHALL name the commit, the Apache-2.0 license, the
requirements trim method, and the cut list. The upstream directories
`chapters/`, `chapter_appendices/`, `metacognition/`, `ingestion/`, and
`data/` SHALL stay out of `tools/helix/`.

#### Scenario: A copy matches the pin
- **GIVEN** the upstream source at the pinned commit
- **WHEN** a comparison runs over the four copies
- **THEN** no file differs in bytes from the pin

#### Scenario: The provenance record exists
- **WHEN** a reader opens `tools/helix/VENDOR.md`
- **THEN** the file names the commit, the license, the trim method, and the cut list

#### Scenario: The excluded trees stay out
- **WHEN** a reader lists `tools/helix/`
- **THEN** no excluded upstream directory name appears in the listing

### Requirement: The lab tree stays outside the copies
The lab-owned asset tree SHALL stay under `tools/helix/lab_agents/`, outside
every copy. No copy SHALL carry a lab-owned file.

#### Scenario: The lab tree stays outside the copies
- **GIVEN** the per-agent assets under `tools/helix/lab_agents/`
- **WHEN** a comparison runs over the four copies
- **THEN** no copy carries a lab-owned file

### Requirement: The venv holds the trimmed upstream requirements
The file `tools/helix/requirements.txt` SHALL list the upstream root
requirements minus every package that no vendored file imports. The scan
result SHALL stay recorded in `VENDOR.md`. A project-setup registry unit
SHALL build the untracked venv `tools/helix/.venv` from this file. The venv
interpreter SHALL import the vendored framework package.

#### Scenario: The trim matches the import scan
- **WHEN** an import scan runs over the four copies
- **THEN** no vendored file imports a package that the requirements file omits
- **AND** the package that a framework file imports lazily stays in the list

#### Scenario: The setup unit builds the venv
- **GIVEN** a tree without `tools/helix/.venv`
- **WHEN** the registry unit install runs
- **THEN** the venv exists and its interpreter imports the framework package

### Requirement: The lab CLI exposes the six commands over the registry
The CLI `tools/helix/helix_lab.py` SHALL run the commands `create`,
`update`, `round`, `promote`, `status`, and `history`. The CLI SHALL be
stdlib-only outside the commands that need the framework. `--json` SHALL
give machine output. The CLI SHALL exit 0 on success and 2 on an operational
failure. A failure message SHALL name one next action. A command that needs
the venv SHALL name the setup command when the venv is absent.

#### Scenario: A create registers a new agent
- **GIVEN** a registry that holds no agent with the id
- **WHEN** `create` runs with the id and the task domain
- **THEN** the exit code is 0 and the registry holds the id with the domain

#### Scenario: A duplicate create fails with a next action
- **GIVEN** a registry that holds an agent with the id
- **WHEN** `create` runs again with the same id
- **THEN** the exit code is 2 and the message names `update` as the next action

#### Scenario: Status reads the registry as JSON
- **WHEN** `status --json` runs against a registry with one agent
- **THEN** the exit code is 0 and the JSON names the agent and its domain

#### Scenario: The absent venv names the remediation
- **GIVEN** a tree without `tools/helix/.venv`
- **WHEN** `round` runs for an agent
- **THEN** the exit code is 2 and the message names the setup command

### Requirement: A round records candidates and promotion stays a human gate
The `round` command SHALL run the eval cases of one agent with the hermetic
judges and record each candidate version with its measurement. The `promote`
command SHALL record one promotion for one named candidate. No command SHALL
promote a candidate without the operator naming it.

#### Scenario: A round records a candidate
- **GIVEN** an agent with eval cases and the hermetic judge
- **WHEN** `round` runs for the agent
- **THEN** the exit code is 0 and the archive holds the candidate with its measurement
- **AND** a round summary JSON file lands under `reports/helix/<agent>/`

#### Scenario: A promotion needs the operator
- **GIVEN** a round that recorded one candidate
- **WHEN** `promote` runs with the candidate name
- **THEN** the exit code is 0 and a promotion record JSON file lands under `reports/helix/<agent>/`

#### Scenario: A promotion without a candidate fails
- **WHEN** `promote` runs with no candidate name
- **THEN** the exit code is 2 and the message names one next action

### Requirement: The default lane stays hermetic and the live lane stays opt-in
A round SHALL make no network call when `ZAI_API_KEY` is unset. The scripted
and recorded judges SHALL replace the model in that lane. The live lane SHALL
run only when the operator sets `ZAI_API_KEY` and names the live choice.

#### Scenario: The default round makes no network call
- **GIVEN** `ZAI_API_KEY` unset
- **WHEN** `round` runs for an agent with the scripted judge
- **THEN** the exit code is 0 and no network call leaves the host

#### Scenario: The live lane refuses an absent key
- **GIVEN** `ZAI_API_KEY` unset
- **WHEN** the round names the live choice
- **THEN** the exit code is 2 and the message names `ZAI_API_KEY`

### Requirement: The records land as JSON and the archive stays untracked
Round summaries and promotion records SHALL be JSON files under
`reports/helix/<agent>/` and SHALL stay version-controlled. The SQLite
archive SHALL stay untracked runtime state under the same directory.

#### Scenario: A round leaves readable records
- **WHEN** a round finishes for an agent
- **THEN** a summary JSON file exists under `reports/helix/<agent>/`
- **AND** the ignore rules cover the SQLite path

### Requirement: The vendor smoke lane runs behind one gate variable
The e2e test under `tests/` SHALL run the upstream suite through the venv
interpreter only when `HELIX_VENDOR_E2E` is `1`. Without the value the test
SHALL skip. The lane SHALL ignore every upstream test module that imports an
excluded upstream tree. The lane SHALL run from `tools/helix/` as the
working directory.

#### Scenario: The lane skips without the variable
- **WHEN** the root suite runs without `HELIX_VENDOR_E2E`
- **THEN** the smoke lane test reports a skip

#### Scenario: The lane runs the kept modules only
- **GIVEN** the venv built and `HELIX_VENDOR_E2E` at `1`
- **WHEN** the smoke lane runs
- **THEN** the exit code is 0 and no excluded-tree module runs
