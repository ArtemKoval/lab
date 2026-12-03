# crm-supplychain-domain Specification

## Purpose
The supplychain pack runs the fulfillment desk of Harborline Outfitters, an
online retailer, on the crm engine. Desk workers take customer orders as
release requests, release the stocked lines against the customer's
fulfillment agreement, and walk each order through the funnel: received,
allocation, pick, ship, deliver. The authorized release value is the pack's
numeric outcome, the pack prices it in dollars, and a release over the
5,000 dollar limit needs the fulfillment lead's sign-off. The pack carries
the words, the rules, the seed data, the instructions, and the evals of the
domain, and the engine reads it through the one loader with no engine edit.

## Requirements

### Requirement: The manifest of the pack
The pack at `crm/domains/supplychain/` SHALL carry a manifest with every
key the validator requires. The name is `supplychain`, and `engine_api` is
2. The settings carry `award_approval_limit` at 5000.0, and `config`
describes that setting. The documents are `wording` and `manual`. The seed
names the five files. The resolutions are `approve`, `decline`, and
`refer`. The outcome `release` binds to `resolve`, and the effect on
`release` is gated.

#### Scenario: The validator passes the pack
- **GIVEN** the pack folder with all of its files
- **WHEN** `uv run python validate.py supplychain` runs from `crm/`
- **THEN** the exit code is 0, and no finding names a pack file

### Requirement: The pack is loadable
The loader SHALL load the pack when `CRM_DOMAIN` names `supplychain`, with
no loader edit. The pack tests SHALL load the pack and SHALL pin the rules
and protocol contract signatures.

#### Scenario: The loader loads the pack
- **GIVEN** `CRM_DOMAIN` set to `supplychain`
- **WHEN** the engine loads the pack
- **THEN** the manifest passes the declaration examinations, and the pack is the active pack

### Requirement: The release request line shape
The request line of an approved release SHALL carry the kind `item`, a
`description` with the product and its SKU, a `quantity` with the units,
the `amount` with the line value in dollars, and zero nights and hours.

#### Scenario: The taught line builds
- **GIVEN** a request line with the kind `item`, the product and SKU, the quantity 3, and the amount 1350
- **WHEN** the engine builds the line model
- **THEN** the model accepts the line

### Requirement: The release arithmetic
The rules module SHALL define `work_out_award(contract, plans, request,
approval_limit)`. The arithmetic SHALL sum the release line amounts, SHALL
subtract the request field `paid_by_others` as the value already released
against the order, SHALL floor the total at zero, SHALL cap the total at
the plan field `release_cap`, SHALL record every step, and SHALL return
the release value.

#### Scenario: A stocked release computes
- **GIVEN** a standard agreement with `release_cap` at 4000, and a request with two stocked lines of 1800 and 1200, and no value released before
- **WHEN** `work_out_award` computes the release value
- **THEN** the award is 3000, and the steps name each stocked line

#### Scenario: An order with prior releases nets the remainder
- **GIVEN** a standard agreement with `release_cap` at 4000, a request with stocked lines that total 3000, and `paid_by_others` at 1200
- **WHEN** `work_out_award` computes the release value
- **THEN** the award is 1800, and one step names the value released before

#### Scenario: A release past the cap truncates
- **GIVEN** a priority agreement with `release_cap` at 8000, and a request with one stocked line of 9400
- **WHEN** `work_out_award` computes the release value
- **THEN** the award is 8000, and one step names the cap of the tier

#### Scenario: A request under prior releases floors at zero
- **GIVEN** a request with stocked lines that total 1200, and `paid_by_others` at 1400
- **WHEN** `work_out_award` computes the release value
- **THEN** the award is 0, and one step names the floor

### Requirement: The sign-off question
The rules module SHALL define `needs_sign_off(award, approval_limit)`. It
SHALL return true when the release value exceeds the approval limit of
5000 dollars.

#### Scenario: A network release over the limit needs sign-off
- **GIVEN** a network agreement with `release_cap` at 12000, and a request with stocked lines that total 7200
- **WHEN** `work_out_award` computes the release value, and `needs_sign_off` reads it
- **THEN** the award is 7200, and `needs_sign_off` returns true

### Requirement: The protocol verbs
The protocol module SHALL define `resolve`, `gate`, `execute`, `summarize`,
and `metric`. `resolve` SHALL return the release value of the rules for the
case and the request. `gate` SHALL return the sign-off question of the
rules. `execute` SHALL return the release record with the case reference
and the amount from the outcome. `summarize` SHALL return the worker line
with the amount. `metric` SHALL return the amount in the payload as a
number.

#### Scenario: Resolve returns the rules value
- **GIVEN** an approved case with its agreement, and a request with two stocked lines
- **WHEN** `resolve` runs with the pack config
- **THEN** the award equals the award of `work_out_award` for the same request

#### Scenario: Gate asks the sign-off question
- **GIVEN** an outcome with the award at 7200, and the approval limit at 5000
- **WHEN** `gate` runs
- **THEN** it returns true

#### Scenario: The worker line names the release
- **GIVEN** an outcome with the award at 3000
- **WHEN** `summarize` runs
- **THEN** the line names 3000 and the release

#### Scenario: The release record names the case and the amount
- **GIVEN** an approved case, and an outcome with the award at 3000
- **WHEN** `execute` runs
- **THEN** the record carries the case reference and 3000

#### Scenario: The metric reads the amount
- **GIVEN** a payload with the amount at 3000
- **WHEN** `metric` runs
- **THEN** it returns 3000

### Requirement: The seed data of the pack
The seed files SHALL describe Harborline Outfitters, at least two desk
workers with one fulfillment lead allowed over the limit, at least six
customers, agreements on the `standard`, `priority`, and `network` tiers,
and at least eight order releases with a waiting status, over the case
types `release`, `expedite`, and `backorder`. Every seed record
SHALL satisfy the engine record models. The pack tests SHALL load every
record into the engine models before the smoke gate.

#### Scenario: Every seed record fits the engine models
- **GIVEN** the seed files of the pack
- **WHEN** the pack test loads each record into the engine model of its kind
- **THEN** no record raises, and the pack test passes

### Requirement: The seed fills the queue
The seed command SHALL fill the database from the pack including the
security files, and the same seed SHALL rebuild the same queue.

#### Scenario: The seed fills the queue
- **GIVEN** a fresh database, and `CRM_DOMAIN` set to `supplychain`
- **WHEN** the seed command runs
- **THEN** the database holds the order releases, the customers, the
  agreements, and the desk workers of the pack, and every release waits

#### Scenario: The smoke run works three cases
- **GIVEN** the pack with its seed and its instructions
- **WHEN** `uv run python smoke.py supplychain` runs from `crm/`
- **THEN** the exit code is 0, and three decision lines print

### Requirement: The wording carries the tier terms
The wording `wording` SHALL carry the fulfillment terms of each service
tier, with the release cap, the stocked-line rule, the goods classes the
desk does not release, and the ship-to region gate of the agreement.

#### Scenario: The wording names the tiers' release caps
- **GIVEN** the wording document
- **WHEN** the document search reads the tier section
- **THEN** the section states the release cap of each of the three tiers

#### Scenario: The wording names the goods gate
- **GIVEN** the wording document
- **WHEN** the document search reads the goods section
- **THEN** the section states the goods classes the desk does not release

### Requirement: The manual carries the funnel and the escalation
The manual `manual` SHALL carry the funnel stages in their order
(received, allocation, pick, ship, deliver), the stocked-line release
rule, the backorder handoff, the expedite rule for the `priority` and
`network` tiers, and the rule that sends a release over 5000 dollars to
the fulfillment lead.

#### Scenario: The manual names the funnel stages in order
- **GIVEN** the fulfillment manual
- **WHEN** the document search reads the funnel section
- **THEN** the section states the five funnel stages in their order

#### Scenario: The manual names the sign-off threshold
- **GIVEN** the fulfillment manual
- **WHEN** the document search reads the escalation section
- **THEN** the section states that a release over 5000 dollars needs the fulfillment lead

### Requirement: The instructions name served tools only
The pack SHALL carry the four instruction files `case`, `queue`, `recipe`,
and `improver`. They SHALL name only the tools the engine serves, and
SHALL teach the line shape of the arithmetic requirement. The validator
SHALL find no upstream tool word in the instruction text. A pack test SHALL
pin the served tool list over the four instruction files.

#### Scenario: The validator finds no upstream tool word
- **GIVEN** the instruction files of the pack
- **WHEN** `uv run python validate.py supplychain` runs from `crm/`
- **THEN** no finding names an upstream tool word in the instructions

#### Scenario: The pack test pins the served tools
- **GIVEN** the instruction files of the pack
- **WHEN** the pack test collects the tool names in the text
- **THEN** every named tool is in the served list of the engine

### Requirement: The eval records
The decision evals SHALL give one expected decision for every seed case.
Each record SHALL carry the keys the seed reads: `case_id`, `decision`,
`award`, `tiny`, `reason`, and `reference`, plus pack extras. A pack test
SHALL prove that every seed case has a decision, that the held-out
cases name no queued case, and that the award of an approval record
equals the value the rules compute for the same case.

#### Scenario: Every seed case has a pinned decision
- **GIVEN** the decision evals and the seed cases
- **WHEN** the pack test compares the two sets
- **THEN** every seed case id names a decision, and no held-out case id names a queued case

#### Scenario: An approval award matches the rules value
- **GIVEN** an approval record in the decision evals
- **WHEN** the pack test computes the rules value for the same case
- **THEN** the record award equals the computed value

### Requirement: The eval coverage
The eval set SHALL cover an approved standard release, a declined release
with a goods class the agreement does not cover, a declined release on an
expired agreement, a referred expedite on a standard agreement, and an
approved release over the sign-off limit.

#### Scenario: The eval set covers the funnel and the service rules
- **GIVEN** the decision evals
- **WHEN** the decisions are read
- **THEN** the set holds one approve, one decline for the goods class, one
  decline for the expired agreement, one refer for the expedite gate, and
  one approve over the limit

### Requirement: The e2e flow runs the supplychain pack
The e2e suite SHALL accept `CRM_DOMAIN=supplychain`. With it, the worker
selection and the storage state SHALL follow the pack, the insurance specs
SHALL stay out of the run, and the supplychain flow spec SHALL sign in a
desk worker, open the queue, open one order release, and see the pack
words. Without it, the default run SHALL stay on the insurance pack with
no change.

#### Scenario: The supplychain flow signs in and reads the queue
- **GIVEN** `CRM_DOMAIN` set to `supplychain`, and the e2e stack up
- **WHEN** the supplychain flow spec signs in as the fulfillment lead and opens the queue
- **THEN** the queue shows the seed order releases of the supplychain pack

#### Scenario: The default run stays on insurance
- **GIVEN** `CRM_DOMAIN` not set, and the e2e stack up
- **WHEN** the default e2e run finishes
- **THEN** the suite passes on the insurance pack as before

#### Scenario: The flow spec captures the docs screenshots
- **GIVEN** `CRM_DOMAIN` set to `supplychain`, and `WIKI_SHOTS_DIR` set to the docs folder
- **WHEN** the supplychain flow spec runs with the variable named
- **THEN** the folder holds a capture of each main step, and no model call leaves the host

### Requirement: The fulfillment vocabulary of the pack
The supplychain manifest SHALL carry a vocabulary section with the `money`
award format, the fulfillment-desk labels for the keys the dashboard
renders, the agreement card rows, and the refusal messages the pack authors
in its own words, with the award placeholder where the engine fills the
amount. The vocabulary SHALL carry no trip, traveler, or insurance word on
a label.

#### Scenario: The queue speaks the fulfillment desk
- **GIVEN** `CRM_DOMAIN` set to `supplychain`
- **WHEN** a desk worker opens the queue
- **THEN** the columns read the fulfillment desk's words, and the value
  column carries no insurance word

#### Scenario: The agreement card renders
- **GIVEN** a case of a customer with an agreement
- **WHEN** a desk worker opens the case
- **THEN** the agreement section shows the agreement number, the tier, the
  ship-to region, the ordered date, the promised delivery date, the order
  value, the member since date, and the desk, and names none of plan,
  add-ons, trip, or travelers

#### Scenario: The over-limit refusal carries the pack's words
- **GIVEN** the supplychain pack's over-limit message
- **WHEN** the desk worker approves a release over the limit
- **THEN** the refusal states the sign-off rule in the pack's words, with the limit in the `{limit}` placeholder

#### Scenario: The hold note carries the release value
- **GIVEN** a held release over the limit
- **WHEN** the case page renders the hold note
- **THEN** the hold text names the release value in the `{award}` placeholder

### Requirement: The desk's decision words
The supplychain manifest's labels SHALL carry the three action words,
Release the order, Decline the release, and Refer to the fulfillment lead,
and the keys for the amount label, the reason, and the rule sections.

#### Scenario: The desk sees its words
- **GIVEN** a waiting release and a desk worker signed in
- **WHEN** the case page renders
- **THEN** the desk's form reads the fulfillment desk's words with the pack's amount label, and the award comes from the case items through the rules
