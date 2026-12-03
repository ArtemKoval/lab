# 0022 - Supplychain desk policy carries the fulfillment funnel

- Status: accepted
- Date: 2026-12-03

## Context

The supplychain pack (the port of the `accountable` course build, shifted
to a customer-order fulfillment funnel) walks each order through five
stages: received, allocation, pick, ship, deliver. Two homes exist for
that flow. The rules module computes the release value from contract,
plans, request, and approval limit only — the engine contract carries no
stage parameter — so code there cannot see the funnel. The pack policy
documents can. The engine surface carries no pipeline board, and the pack
skill bans engine edits. ADR 0007 fixes the pack seam, and ADR 0020 made
the same move for the garage routing rules. The source's deal board, its
dashboard charts, and its ERP features (quotes, invoices, bills, the
double-entry books) have no engine surface either.

## Decision

The supplychain pack carries the funnel in its policy documents and its
case types. The wording carries the tier terms: the release caps, the
stocked-line rule, the goods classes the desk does not release, and the
ship-to region gate. The manual carries the five funnel stages in their
order, the backorder handoff, the expedite rule, and the escalation over
5000 dollars. The desk names the stage and the rule in the decision
reason. The rules module computes the release arithmetic only. A board or
chart surface is new engine vocabulary under ADR 0007's clause, so it
needs a superseding record and an engine-side proposal of its own.

## Consequences

- The funnel evolves as a policy edit, with no engine release.
- The pack's evals pin the funnel outcomes as decisions, and accuracy
  claims on those evals need human review before anyone trusts them.
- The board, the charts, and the ERP features of the source stay outside
  the pack contract. Each needs its own engine-side proposal and a
  superseding record.
