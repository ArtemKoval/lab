## Context

The lab carries the crm engine with five domain packs: insurance, helpdesk,
opsdemo, library, and garage. The pack seam is `crm/domains/loader.py` plus
the manifest contract of ADR 0007. The vocabulary feature (ADR 0019) lets a
pack rename every engine noun on the dashboard. ADR 0020 puts desk policy
in the pack documents. The public course repository
`ed-donner/accountable` carries a sales CRM build: organizations, contacts,
deals on a six-stage board, activities, and a product price list. The
builds sit on the week branches. `main` holds the documents only, among
them the intent document at `docs/intent.md`. The
operator settled the shape of this port: the behavior re-homes as the
sixth domain pack, the deal pipeline shifts to a customer-order
fulfillment funnel, and the AI-vision ask becomes a new opt-in e2e lane.

The grill pass went to the operator for the material forks, and the fork
answers stand: the funnel is fulfillment, and the vision lane is a new
opt-in lane. The codebase answered the rest: the award format is `money`
(the loader allows money and days only), the line kinds are a closed
engine Literal, so no pack kind exists, the request field
`paid_by_others` re-semantics to the value already released against the
order, the plan fields are pack-owned, and the change is ungoverned, so
gates.yaml and rubrics sit outside the required artifact closure.

The ported pieces attach at these points:

```
lab repository
  crm engine
    backend + agent + context + auth        engine core (lab, unchanged)
    pack seam: crm/domains/loader.py + manifest contract (ADR 0007)
      insurance | helpdesk | opsdemo | library | garage | <<PORT>> supplychain
    GET /api/pack serves the declarations and the vocabulary payload
      <<PORT>> the supplychain vocabulary travels the existing feature
    dashboard renders the pack vocabulary (ADR 0019) — no dashboard edit
    e2e (playwright): default insurance | library flow | garage flow
                                       | <<PORT>> supplychain flow + vision lane
  <<PORT>> crm/domains/supplychain/**
           manifest, rules, protocol, policy, context, data,
           instructions, evals, tests
  <<PORT>> crm/e2e/supplychain_flow.spec.ts, vision.spec.ts, vision_rubric.json
  <<PORT>> docs: wiki page with screenshots, CLAUDE.md rows, crm README,
           crm-app skill rows
```

The diagram reads as a container view: the engine containers (backend,
agent, dashboard, auth) stay fixed, the pack and the two e2e lanes attach
at the loader, the vocabulary payload, and the playwright config, and no
arrow crosses into the engine core.

## Goals / Non-Goals

**Goals:**

- The fulfillment desk runs end to end as the supplychain pack on the
  engine contract, with the engine untouched.
- The pack passes the validator, the smoke run, the pack tests, and the
  ordinary gates: 100 percent line and branch coverage of the pack code,
  mutation with no survivors on the rules and the protocol, crapper,
  dryer, and complexity at 10 or less.
- The opt-in vision lane grades the pack pages against a rubric file, and
  the default suite stays hermetic.
- The docs carry the pack: the wiki page with screenshots, the CLAUDE.md
  rows, the crm README rows, and the crm-app skill rows.

**Non-Goals:**

- No engine edit. The pack skill bans it, and the pack contract already
  carries every surface the pack uses.
- No promotion of the pack or the lane into the dspy-gate governed
  registry.
- No port of upstream code: the Next.js frontend, the FastAPI backend, and
  the Supabase wiring stay in the source repository.
- No board or chart UI. The engine surface carries no pipeline board, and
  the funnel lives in the pack policy and the case types.
- No CI run of the vision lane. No key exists in CI, and a merge burns no
  model spend.

## Decisions

- **Pack name `supplychain`, display name `Harborline Outfitters`.** Case
  ids `ORD-2001` and up, case types `release`, `expedite`, and `backorder`,
  worker ids `FUL-xx`, customer ids `CUS-20xx`. Alternative rejected: the
  pack name `fulfillment` — the operator's request names the supply chain,
  and `fulfillment` reads as one stage of the funnel, not the desk.
- **The manifest vocabulary carries the noun mapping.** The case is the
  order release, the contract is the fulfillment agreement, the worker is
  the fulfillment clerk, the award is the release value in dollars, the
  outcome is `release`, and the benefit word is `order`. The trip block
  re-semantics: destination is the ship-to region, departs_on is the
  ordered date, returns_on is the promised delivery date, and trip_cost is
  the order value. `travelers` stays in the seed records for the engine
  model and stays off the agreement card, in the garage pattern. This
  mirrors ADR 0019 and the library and garage trip reuse. Alternative
  rejected: a dashboard change per pack — the vocabulary feature exists
  exactly for this, and the core dashboard carries no domain word of its
  own.
- **The release arithmetic mirrors the insurance award shape.**
  `work_out_award` sums the stocked line amounts, subtracts
  `paid_by_others` as the value already released against the order, floors
  the total at zero, caps the total at the plan field `release_cap`,
  records every step, and answers the sign-off question over the limit of
  5000. The request line carries the kind `item`, an `amount` per stocked
  line, the unit count in `quantity`, and zero nights and hours.
  Alternative rejected: a new line kind `backorder` — the engine Literal
  is closed, and the pack skill bans the engine edit. The request carries
  the stocked lines only, and the manual teaches the backorder handoff.
- **The funnel lives in pack policy, not code.** The wording carries the
  fulfillment terms of the three tiers, with the release caps, the
  stocked-line rule, the goods classes the desk does not release, and the
  ship-to region gate. The manual carries the funnel stages in their order
  (received, allocation, pick, ship, deliver), the backorder handoff, the
  expedite rule for the `priority` and `network` tiers, and the escalation
  rule over 5000 dollars. The desk names the funnel stage and the rule in
  the decision reason. ADR 0022 records the decision. Alternative
  rejected: encode the stage flow in the rules module — the engine calls
  `work_out_award` with contract, plans, request, and approval limit only,
  and no stage rides the call.
- **A curated catalog of about 30 SKUs in the reference data.** Each demo
  order carries the stocked counts, the goods class, or the region fact
  that decides it. The full price list of the source stays in the source
  repository. The SKU facts carry name, SKU code, goods class, ship-to
  regions, unit price, and free stock.
- **The seed mirrors the source sample-data spirit.** Eight orders: a
  standard release at the base value, a remainder release with
  `paid_by_others`, a cap-truncated priority release, a network release
  over the sign-off limit, a perishables decline at the goods gate, an
  expired-agreement decline, an expedite on a standard agreement (refer),
  and a backorder handoff. Six customers across industries, agreements on
  the three tiers, two desk workers with the fulfillment lead allowed over
  the limit, and the company record with currency USD and the 5000 limit.
  Alternative queue scale: more orders would not add a rule to prove.
- **The vision lane is e2e tooling beside the flow spec.** New files:
  `crm/e2e/vision.spec.ts` and `crm/e2e/vision_rubric.json`. The lane runs
  only with `CRM_VISION_E2E=1` and a key in `ZAI_API_KEY`, and skips
  otherwise. It captures the queue, one order release, the scoreboard, and
  the settings into the e2e results folder, makes one call per page, reads
  a JSON verdict, fails on a failed verdict, and writes one report beside
  the captures. The endpoint and the model pin sit in one place with the
  `VISION_MODEL` override, on the z.ai path the lab already holds a key
  for, and the default model is a GLM vision model, with the exact id
  pinned after one verified call. The token budget is pinned. The docs screenshots do not
  ride the lane: the flow spec captures them through its
  `WIKI_SHOTS_DIR` mode, with no key and no model call, in the
  `wiki_flow.spec.ts` pattern. Alternative rejected: a
  vision call on every e2e run — the suite stays hermetic, and no key
  rides CI. Alternative rejected: a vision service beside the backend —
  the lane is test tooling, not app code.
- **Docs and setup stay in the closed world.** The wiki page follows
  `docs/wiki/Library-Domain.md`: the mapping table, the rules, the flow,
  the screenshots, and the try-it commands. The screenshots come from the
  flow spec's `WIKI_SHOTS_DIR` capture into
  `crm/docs/screenshots/supplychain/`.
  The CLAUDE.md pack rows, the crm README rows, and the crm-app skill rows
  are edits to existing files. No new component kind appears: no new hook,
  no new tool, no new permission, no registry line.
- **The ordinary gates at lab standards.** The pack tests in
  `crm/domains/supplychain/tests/` pin the contract signatures, the seed
  records, the served tools over the four instruction files, and the eval
  sets, and they prove every stocked order line matches the curated
  catalog. The e2e lane adds the supplychain branch to
  `crm/playwright.config.ts` in the garage pattern: the variable
  passthrough, the ignore set, and the auth state.

## Divergences

- **The source's board, dashboard charts, and ERP features stay out.** The
  pipeline board, the cash flow chart, the quotes, the invoices, the
  bills, and the double-entry books have no engine surface, and the pack
  skill bans engine edits. The funnel exists as desk policy and case
  types. The follow-up lives in the handover issue: a board surface needs
  an engine proposal of its own.
- **The source's sign-in and shared-database model stay out.** The engine
  carries its own worker model and dev auth, and the pack seeds its own
  workers.
- **The engine money format is native here.** The loader renders the
  `money` award with the dollar prefix, and the pack prices in USD, so the
  garage divergence on the money prefix does not arise.
- **The vision verdict rides the model's judgment.** The rubric wording
  and the pinned token budget keep the calls small, and the lane stays
  opt-in and local-only, so a red vision run never blocks a merge.
