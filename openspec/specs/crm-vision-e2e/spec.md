# crm-vision-e2e Specification

## Purpose
The AI-vision lane is an opt-in e2e lane of the crm suite. The lane
captures the pages of the active pack, sends each screenshot to a vision
model with a rubric file, and asserts the verdicts. The lane grades what
the deterministic specs cannot examine: the visual quality of a page. The
lane runs only when an operator names it, and the default suite stays
hermetic with no network call and no model call.

## Requirements

### Requirement: The lane stays out of the default run
The vision lane SHALL run only when `CRM_VISION_E2E` is `1` and
`ZAI_API_KEY` names a key. Without either value, every vision test
SHALL skip, and the suite SHALL make no network call and no model call.
The lane SHALL ship in the supplychain branch of the playwright config,
beside the pack flow spec. The default run SHALL collect no vision test.

#### Scenario: The lane skips without the flag
- **GIVEN** `CRM_VISION_E2E` unset, and the supplychain e2e stack up
- **WHEN** the supplychain e2e run finishes
- **THEN** every collected vision test reports a skip, and no vision call leaves the host

#### Scenario: The default run collects no vision test
- **GIVEN** `CRM_DOMAIN` not set, and the e2e stack up
- **WHEN** the default run collects its tests
- **THEN** no vision test is in the collected set

#### Scenario: The lane skips without a key
- **GIVEN** `CRM_VISION_E2E` at `1`, and `ZAI_API_KEY` unset
- **WHEN** the supplychain e2e run finishes
- **THEN** every vision test reports a skip

### Requirement: The capture set
The lane SHALL capture one screenshot of each of the four pages: the
queue, one order release, the scoreboard, and the settings. The lane SHALL
write each capture into the results folder of the e2e run. The
documentation pages take their captures from the flow spec's
`WIKI_SHOTS_DIR` mode, which needs no key.

#### Scenario: The lane captures the four pages
- **GIVEN** `CRM_VISION_E2E` at `1`, a key in place, and the supplychain stack up
- **WHEN** the vision lane runs
- **THEN** the results folder holds one capture of each of the four pages

### Requirement: The rubric grades each capture
The rubric file `crm/e2e/vision_rubric.json` SHALL carry a section per
pack it serves, with one rule set per page. A rule set names the words
the page must show and its layout rules. This change ships the
supplychain section. The lane SHALL make one vision call per capture, with the
rule set of that page in the prompt, and SHALL read a JSON verdict
with `page`, `pass`, and `findings`. A verdict with `pass` at false SHALL
fail the test, with the findings in the failure message.

#### Scenario: A passing capture passes
- **GIVEN** a capture that satisfies every rule of its page
- **WHEN** the vision model reads the capture with the rubric
- **THEN** the verdict carries `pass` at true, and the test passes

#### Scenario: A failing verdict fails with the findings
- **GIVEN** a capture with clipped text on the queue
- **WHEN** the vision model reads the capture with the rubric
- **THEN** the verdict carries `pass` at false with the finding, and the test fails with the finding in its message

### Requirement: The verdicts land in a report
The lane SHALL write one report file per run, with one entry per page:
the page name, the verdict, and the findings. The report SHALL land in the
results folder of the e2e run, a path the repository ignores.

#### Scenario: The report lands outside the tracked tree
- **GIVEN** a vision lane run with its verdicts
- **WHEN** the lane finishes
- **THEN** the report file sits in the results folder, and `git status` lists no report file

### Requirement: The model pin and the call budget
The lane SHALL name the z.ai endpoint and its vision model in one place,
with environment overrides. The default model SHALL be a GLM vision model
on the z.ai path. The lane SHALL pin the largest token count per call,
and SHALL make one call per page per run, four calls in total.

#### Scenario: The lane makes one call per page
- **GIVEN** a vision lane run over the four pages
- **WHEN** the lane finishes
- **THEN** the model received four calls, one per page
