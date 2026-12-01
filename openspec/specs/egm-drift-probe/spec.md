# egm-drift-probe Specification

## Purpose

The egm-drift-probe capability pins the protocol that tests the EGM
drift-report skill against one house capability folder. The audit
precedes the install, the sweep runs outside the peak window, every
finding verifies against the tree, the STE note carries the verdict
and the wall time, and the raw sweep report stays out of the tree.

## Requirements

### Requirement: The trust audit precedes any install
The probe SHALL read the upstream skill files and persona files at the
pinned tag before the plugin install, and the probe note SHALL record
the audit result. The probe SHALL NOT install the plugin while any
pinned file stands unread.

#### Scenario: An unread file blocks the install
- **GIVEN** one pinned upstream file stands unread
- **WHEN** the probe reaches the install step
- **THEN** the install does not run and the probe stops with the unread file named

### Requirement: One sweep per probe run
The probe run SHALL execute one drift sweep over one capability folder
with live code, in one context with no subagents. The sweep SHALL start
outside the z.ai peak window, because the run is model-backed.

#### Scenario: The first run targets the peak-hours-gate capability
- **WHEN** the first probe run starts
- **THEN** the sweep reads `openspec/specs/peak-hours-gate` and the code it names

#### Scenario: A run inside the peak window stops
- **WHEN** the sweep would start inside the z.ai peak window
- **THEN** the run stops with the window named

### Requirement: Verification before acceptance
The probe SHALL verify each reported finding against the files the
finding names before the note accepts it. A finding the tree refutes
SHALL carry the refutation in the note, and the note SHALL NOT drop it
in silence.

#### Scenario: A refuted finding stays visible
- **GIVEN** the sweep reports a divergence the tree does not hold
- **WHEN** the verification runs
- **THEN** the note carries the finding with the refutation

### Requirement: The probe note
The probe SHALL write one STE note under `reports/` that carries the
date, the audit result, the verified findings or the no-drift verdict,
and the wall time from `.cc_logging/`. A no-drift verdict SHALL date
the agreement between the spec and the code.

#### Scenario: The note carries the wall time
- **WHEN** a probe run completes
- **THEN** the note names the sweep wall time from the `.cc_logging/` records

#### Scenario: A no-drift verdict dates the agreement
- **GIVEN** the sweep reports no drift
- **WHEN** the note lands
- **THEN** the note dates the agreement between the capability spec and the code

### Requirement: The raw sweep report stays out of the tree
The raw sweep report file SHALL stay outside the repository tree. The
committed diff of a probe run SHALL carry only the STE note and the
spec artifacts.

#### Scenario: The committed diff carries no raw report
- **WHEN** the probe run commits
- **THEN** the diff carries no raw EGM report file
