---
source:
  system: Harborline fulfillment desk operations
  owner: Head of Fulfillment
  reviewed: "2026-12-03"
version: 2026.1
---

# The Harborline fulfillment desk manual

This manual says how the desk reads the fulfillment terms. The terms come
first, and this manual never overrules them.

## 1. The fulfillment funnel

Every order walks five stages: received, allocation, pick, ship, deliver.
The desk decision moves an order from received to allocation. The stages
after allocation run in the warehouse, and the desk names the stage the
order reaches in its decision reason.

## 2. The release arithmetic

Harborline's release rules are built into `resolve_outcome`. The tool sums
the stocked line values of the request, subtracts the value the desk
already released against the order, floors the total at zero, caps it at
the tier's release cap, and says whether the release needs the fulfillment
lead's sign-off.

## 3. The line shape

One approved release carries one line per stocked order line:

- `kind` at `item`
- `description` with the product and its SKU code
- `quantity` with the units
- `amount` with the line value in dollars
- `nights` at zero
- `hours` at zero

Leave a line without free stock out of the request. Leave an excluded
goods class out of the request. When the whole order sits outside the
terms, no request goes in.

## 4. The backorder handoff

A line without free stock goes to the warehouse backorder queue. The desk
names the backordered line in the decision reason, with its SKU code, and
releases the stocked lines of the same order. The backorder queue owns the
stage after that.

## 5. The gates, in order

1. An expired agreement releases nothing. The release declines.
2. An excluded goods class releases nothing. The release declines when the
   whole order sits outside the terms, and the excluded line leaves the
   request when other lines stand.
3. A ship-to outside the agreement's region declines the release.
4. An expedite request on the `standard` tier refers to the fulfillment
   lead.
5. When the value already released carries the whole order, the remainder
   floors at zero, nothing releases, and the release declines.

## 6. The escalation

A release over 5,000 dollars is still an approval. The engine holds it for
the fulfillment lead's sign-off, so the order waits instead of moving to
allocation, and the desk refers nothing. Only the fulfillment lead signs
off releases over the limit.

## 7. The desk's authority

The desk clerk approves, declines, and refers within these rules, and
names the funnel stage and the rule sections in every reason. The
fulfillment lead signs off releases over the limit and resolves referred
orders.
