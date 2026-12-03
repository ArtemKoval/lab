## Why

The public course repository `ed-donner/accountable` carries a sales CRM
build: organizations, contacts, a deal pipeline, activities, and a product
price list. The behavior exists outside this repository. The operator
directs a shift of the pipeline to a customer-order fulfillment funnel.
This change carries the behavior into the crm engine as the sixth domain
pack, at the pack standard of the garage and library packs, and adds an
opt-in AI-vision e2e lane. The other packs pin their pages with word and
role assertions only. The vision lane gives this pack a rubric examination
of each page by a vision model.

## What Changes

- Add the `supplychain` domain pack at `crm/domains/supplychain/`: the
  manifest, the rules, the protocol, the policy documents, the context
  files, the seed data, the pack tests, and the pack evals. The manifest
  declares `engine_api: 2`, the outcome `release` bound to `resolve`, and
  `award_approval_limit: 5000.0`.
- The pack maps the engine nouns to the fulfillment desk's nouns: a case is
  one order release, a customer is the buyer of record, a contract is the
  fulfillment agreement with its service tier, a worker is a fulfillment
  clerk, the award is the authorized release value in dollars, and the
  outcome is the release.
- The engine contract stays unchanged: `award_format` stays `money`, the
  closed `Line.kind` set stays as the engine declares it, and the pack adds
  no new kind. The request lines are the stocked lines of the order.
  `paid_by_others` carries the value already released against the order.
  The plan fields stay pack-owned, and each service tier carries its
  `release_cap`.
- The release arithmetic sums the stocked line values of the request,
  subtracts the value already released against the order, caps the total at
  the agreement tier's release cap, and floors the total at zero. A release
  over the 5,000 dollar limit needs the fulfillment lead's sign-off.
- The fulfillment funnel (received, allocation, pick, ship, deliver) lives
  in the pack policy and the case types. The engine surface stays
  unchanged: the desk decides `approve`, `decline`, or `refer`. No pipeline
  board UI moves: the funnel stages are data and words, and the desk stays
  the one surface.
- Port the sample-data spirit of the source: customers across industries,
  orders at each funnel stage, and a product catalog as the pack reference
  data. No upstream code moves: the source stack stays in the source
  repository.
- The pack carries the self-improvement wiring the other packs carry:
  `evals/decisions.json`, the held-out eval sets out of the queue, the
  improver and recipe instructions, and the improvement vocabulary. The
  pack instructions name only the tools the engine serves.
- Add the opt-in AI-vision e2e lane: the lane captures the pack pages,
  sends each screenshot to a vision model with a rubric file keyed by
  pack, and asserts the verdicts. The lane runs only when
  `CRM_VISION_E2E=1` and `ZAI_API_KEY` name it, and its default model is
  a GLM vision model on the z.ai path. The default suite
  stays hermetic. The documentation screenshots come from the flow spec's
  `WIKI_SHOTS_DIR` capture, which needs no key.
- Docs: the pack wiki page at `docs/wiki/SupplyChain-Domain.md` with the
  screenshots, the supplychain walk in `docs/wiki/Screenshots.md`, and the
  pack rows in `CLAUDE.md`, `crm/README.md`, and the `crm-app` skill.

## Capabilities

### New Capabilities

- `crm-supplychain-domain`: the supplychain domain pack. The capability
  pins the manifest, the release arithmetic, the sign-off question, the
  protocol verbs, the funnel case types, the seed data, the queue fill,
  the policy documents, the instructions, the pack tests, the eval records
  and coverage, the vocabulary, and the desk words of the pack.
- `crm-vision-e2e`: the opt-in AI-vision e2e lane. The capability pins the
  gating, the rubric file, the capture set, the capture mode that writes
  the doc screenshots, the verdict handling, and the hermetic default run.

### Modified Capabilities

## Impact

- New tree: `crm/domains/supplychain/` with about 30 files, among them the
  pack tests and the pack evals.
- e2e infra: `crm/playwright.config.ts` gains the supplychain branch and
  the vision lane in the established pattern. `crm/e2e/` gains the flow
  spec and the vision lane files. The pack workers file of the e2e helpers
  already reads the pack seed, so it needs no edit.
- Docs: `docs/wiki/SupplyChain-Domain.md`, the supplychain walk in
  `docs/wiki/Screenshots.md`, `CLAUDE.md`, `crm/README.md`,
  `.claude/skills/crm-app/SKILL.md`, and the screenshots at
  `crm/docs/screenshots/supplychain/`.
- No engine file changes: `crm/backend/`, `crm/agent/`, `crm/context/`,
  `crm/domains/loader.py`, `crm/validate.py`, and `crm/smoke.py` stay
  untouched.
- No new Python dependencies, and no new Node dependencies. The lane calls
  the vision model over the built-in HTTP client. No registry change: the
  loader discovers the pack by name, and `CRM_DOMAIN=supplychain` selects
  it.
- Merge method: the proposal pull request merges before implementation
  starts. The implementation pull request merges before the archive pull
  request.
