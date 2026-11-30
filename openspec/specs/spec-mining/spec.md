# spec-mining Specification

## Purpose

The spec-mining capability audits the repository against the OpenSpec
specs. One opt-in, read-only run names the live units without capability
coverage, the archived deltas that drifted from the specs, and the merged
commit weight of each uncovered area.

## Requirements

### Requirement: The tree scan
The `spec_mining` CLI SHALL carry a read-only tree scan that matches each
repo surface unit against the capability names in `openspec/specs/`. The
match SHALL use the alias, project, and coverage data file in the package.
The unit set covers the tools, the hooks, the skills, and the projects. A
unit with no capability match SHALL report as uncovered.

#### Scenario: A tool with no capability reports as uncovered
- **GIVEN** the tree holds `tools/widget_maker` and no capability name or alias matches it
- **WHEN** the tree scan runs
- **THEN** the report names `widget_maker` as uncovered

#### Scenario: An alias keeps a unit off the uncovered list
- **GIVEN** the data file maps the unit `tools/spec_ste_check` to the capability `spec-ste-enforcement`
- **WHEN** the tree scan runs
- **THEN** `spec_ste_check` stays off the uncovered list

#### Scenario: A skill with no coverage entry reports as uncovered
- **GIVEN** `.claude/skills/` holds the skill `widget-guide` and the data file carries no entry for it
- **WHEN** the tree scan runs
- **THEN** the report names `widget-guide` as uncovered

### Requirement: The archive drift scan
The CLI SHALL examine the `specs/` delta of each archived change and
compare its scenarios with the scenarios in
`openspec/specs/<capability>/spec.md`. An archived scenario that the
capability spec does not hold SHALL report as drift. An archived change
with no `specs/` delta SHALL stay off the drift scan.

#### Scenario: A missing spec scenario reports as drift
- **GIVEN** the archive holds a change whose delta adds the scenario `Old run` to `old-cap`
- **AND** the spec of `old-cap` does not hold the scenario `Old run`
- **WHEN** the drift scan runs
- **THEN** the report names the scenario `Old run` as drift for `old-cap`

#### Scenario: A synced capability reports no drift
- **GIVEN** the spec of `old-cap` holds every scenario of the archived delta
- **WHEN** the drift scan runs
- **THEN** the report carries no drift entry for `old-cap`

#### Scenario: A change with no delta stays off the drift scan
- **GIVEN** the archive holds a change with no `specs/` directory
- **WHEN** the drift scan runs
- **THEN** that change produces no drift entry

### Requirement: The history ranking
The CLI SHALL count the merged commits that touch each uncovered area and
SHALL order the report by that count. An area with more merged commits
SHALL rank above an area with fewer merged commits.

#### Scenario: A busier area ranks higher
- **GIVEN** the area `tools/widget_maker` holds 10 merged commits
- **AND** the area `docs/widget_guide` holds 2 merged commits
- **AND** both areas report as uncovered
- **WHEN** the ranking runs
- **THEN** `widget_maker` ranks above `widget_guide`

### Requirement: The run output
A run SHALL write `coverage.json`, `report.md`, and one
`drafts/<candidate>/proposal.md` seed per uncovered capability under
`reports/spec_mining/<UTC-date>/`. The run SHALL create no file outside
`reports/spec_mining/`.

#### Scenario: A run writes the report set
- **GIVEN** the tree holds two uncovered units
- **WHEN** a run completes
- **THEN** the run directory holds `coverage.json`, `report.md`, and two seed directories

#### Scenario: The seeds stay out of the planning home
- **GIVEN** a run completed with seeds
- **WHEN** a reader lists `openspec/changes/`
- **THEN** the directory holds no seed entry from the run

### Requirement: The CLI contract
The CLI SHALL carry one `run` subcommand. The CLI SHALL accept a `--json`
flag and SHALL exit 0 on success and 2 on operational failure. A failure
SHALL put the reason on stderr and keep the stdout empty. The CLI
SHALL read the tree, the archive, and `git log` without a network call.

#### Scenario: The JSON output parses
- **WHEN** the CLI runs with `--json`
- **THEN** the output is one JSON object with the tree, the drift, and the ranking sections

#### Scenario: A failed read exits 2
- **GIVEN** the git read fails
- **WHEN** the CLI runs
- **THEN** the exit code is 2 and the reason is on stderr

### Requirement: One run writes the dated report directory
One run SHALL write `reports/spec_mining/<UTC-date>/` with
`coverage.json`, `report.md`, and `drafts/<candidate>/proposal.md`,
one scaffold per uncovered candidate. Outside `drafts/`, a rerun
SHALL replace the files the run owns and SHALL leave any other file
in place. The `drafts/` tree is owned wholesale: a rerun removes it
and rewrites it. The tool SHALL stay read-only on the audited tree
and SHALL use the standard library only.

#### Scenario: A rerun keeps the foreign files outside drafts
- **GIVEN** a foreign file in the run directory outside `drafts/`
- **WHEN** the rerun completes
- **THEN** the rerun replaces the owned outputs and leaves the
  foreign file in place

#### Scenario: The drafts tree rewrites wholesale
- **WHEN** the rerun completes
- **THEN** the `drafts/` tree carries exactly this run's scaffolds

### Requirement: The tree scan names the uncovered units
The tree scan SHALL walk `tools/`, `.claude/hooks/`, `.claude/skills/`,
and the project directories. A unit is covered when its normalized
name matches a capability, when a `units.json` alias maps it to one,
or when its `units.json` coverage entry matches the capability set.
The scan SHALL name every unit the rule does not cover, and SHALL
report the stale `units.json` entries in the payload.

#### Scenario: An aliased unit counts as covered
- **WHEN** a unit's normalized name does not match a capability name
- **THEN** a `units.json` alias or coverage entry still counts the
  unit as covered

#### Scenario: A stale entry gets reported
- **WHEN** a `units.json` entry names no live unit
- **THEN** the payload carries the stale entry in its tree section

### Requirement: The drift scan compares archived scenario names
The drift scan SHALL parse the `ADDED` and `MODIFIED` scenario names
of every archived change delta and SHALL report the names the
capability spec does not hold today. An archived change with no delta
stays out. A capability with no spec directory marks its scenarios.

#### Scenario: A missing scenario name gets reported
- **WHEN** an archived delta carries a scenario name the live spec
  does not hold
- **THEN** the drift scan reports the name

### Requirement: The history ranking counts the merged commits
The history ranking SHALL feed one `git log --name-only --format=%H
main` call into the merged commit count per uncovered area. Ties
order by area name.

#### Scenario: A tie orders by area name
- **WHEN** two uncovered areas carry the same commit count
- **THEN** the ranking orders them by area name

### Requirement: The exit codes name the failure
The tool SHALL exit 0 on a completed run. The tool SHALL exit 2 on a
failed fact call, with the reason on stderr.

#### Scenario: A failed fact call exits 2
- **WHEN** the tool hits a failed fact call
- **THEN** the tool exits 2 and the reason lands on stderr
