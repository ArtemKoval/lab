## 1. The pack tree

- [ ] 1.1 Create `crm/domains/supplychain/` with `manifest.json`: the name
  `supplychain`, `engine_api` 2, the settings with
  `award_approval_limit` at 5000.0, the documents `wording` and `manual`,
  the seed files, the resolutions, the outcome `release` bound to
  `resolve` with the gated effect, and the vocabulary section with the
  noun mapping of the design.
- [ ] 1.2 Write `rules.py` with the release arithmetic (sum the stocked
  lines, subtract `paid_by_others`, floor at zero, cap at
  `release_cap`, record every step) and the sign-off question, with
  `tests/test_supplychain_rules.py`.
- [ ] 1.3 Write `protocol.py` with the five verbs and the release record,
  with `tests/test_supplychain_protocol.py`.
- [ ] 1.4 Write `policy/wording.md` (tier terms, stocked-line rule, goods
  gate, region gate) and `policy/manual.md` (funnel stages in order,
  backorder handoff, expedite rule, escalation over 5000 dollars).
- [ ] 1.5 Write the five context files: `glossary.yaml`, `plans.yaml`,
  `data_dictionary.yaml`, `case_rules.yaml`, and `reference_data.yaml`
  with the curated catalog of about 30 SKUs.
- [ ] 1.6 Write the seed files: `company.json`, `workers.json`,
  `customers.json`, `contracts.json`, `cases.json` (eight orders over the
  three case types), `improvement.json`, `models.json`, and the three
  `security/` files.
- [ ] 1.7 Write the four instruction files `case.md`, `queue.md`,
  `recipe.md`, and `improver.md`, with the served tools only and the
  taught line shape.
- [ ] 1.8 Write `evals/decisions.json`, `evals/held_out_cases.json`, and
  `evals/held_out_decisions.json` with the coverage of the eval
  requirement.
- [ ] 1.9 Write `tests/test_supplychain_pack.py` and
  `tests/test_supplychain_assignment.py`: the loader pin, the seed
  records in the engine models, the served-tool pin, the eval coverage,
  the card-row pin, and the catalog match.

## 2. The e2e lanes

- [ ] 2.1 Extend `crm/playwright.config.ts` with the supplychain branch in
  the garage pattern: the variable passthrough, the ignore sets, and the
  worker storage state.
- [ ] 2.2 Write `crm/e2e/supplychain_flow.spec.ts`: sign in as the
  fulfillment lead, open the queue, open one order release, and pin the
  pack words.
- [ ] 2.3 Write `crm/e2e/vision.spec.ts` and `crm/e2e/vision_rubric.json`:
  the gated lane with the four captures, one call per page over the z.ai
  endpoint with `ZAI_API_KEY`, the JSON verdicts, the report in the
  results folder, and the endpoint and model pins with the `VISION_MODEL`
  override.
- [ ] 2.4 Confirm the vision report path sits in the ignored results
  folder. Name a new ignore entry only when it does not.

## 3. The docs

- [ ] 3.1 Write `docs/wiki/SupplyChain-Domain.md`: the mapping table, the
  rules, the flow of one order, the screenshots, and the try-it commands.
- [ ] 3.2 Capture the screenshots into
  `crm/docs/screenshots/supplychain/` through the flow spec's
  `WIKI_SHOTS_DIR` capture, and extend `docs/wiki/Screenshots.md` with the
  supplychain walk.
- [ ] 3.3 Add the pack rows to `CLAUDE.md`, `crm/README.md`, and
  `.claude/skills/crm-app/SKILL.md`.

## 4. The gates

- [ ] 4.1 Run `uv run python validate.py supplychain` and
  `uv run python smoke.py supplychain` from `crm/`, both at exit 0.
- [ ] 4.2 Run the pack tests, the crm suite, and the root suite, all
  green.
- [ ] 4.3 Run the ordinary gates: 100 percent line and branch coverage of
  `rules.py`, `protocol.py`, and the pack tests, complexity at 10 or
  less, mutation with no survivors on `rules.py` and `protocol.py`,
  crapper, and dryer.
- [ ] 4.4 Run the e2e supplychain lane green. Run the vision lane with a
  key when one exists, and record the skip when it does not.
- [ ] 4.5 Run `openspec validate port-accountable-supplychain --type
  change --strict` before the archive.
- [ ] 4.6 Run `tools/spec_ste_check` over
  `openspec/changes/port-accountable-supplychain/` before each push.
- [ ] 4.7 Confirm the staged set carries this change's paths only, and
  never a stray settings file.
- [ ] 4.8 Open the handover issue after the merges, with the telemetry
  block and the vision-lane record: the run result, or its skip on a
  keyless host.
- [ ] 4.9 Append the run's lessons to the attempt ledgers of the cited
  memories, and run the residue scan.
