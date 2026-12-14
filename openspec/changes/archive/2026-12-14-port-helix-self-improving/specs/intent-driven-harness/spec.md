## Purpose

The feature-pipeline skill owns the delivery flow of this repository. The
skill gains step 8.5: every invocation examines the agents registry, and the
run creates or updates the self-improving agent for its task. No invocation
skips the step, and fast mode keeps it.

## ADDED Requirements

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
