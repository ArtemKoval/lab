# The supplychain domain

Harborline Outfitters runs as one pack of the crm engine, at
`crm/domains/supplychain/`. The engine carries the queue, the decisions,
the sign-off, and the scoreboard, and the pack carries every fulfillment
word. The port takes the course build of `github.com/ed-donner/accountable`
and shifts its deal pipeline to a customer-order fulfillment funnel.

## The mapping

| Engine noun | Harborline noun |
| --- | --- |
| Case | Order release |
| Customer | Customer of the storefront |
| Contract | Fulfillment agreement, with its tier and its region |
| Worker | Fulfillment clerk, with the lead over the limit |
| Award | Release value in dollars |
| Sign-off | The lead's approval of a release over 5,000 dollars |

## The rules

- The fulfillment funnel walks five stages: received, allocation, pick,
  ship, deliver. The desk decision moves an order from received to
  allocation.
- The `standard` tier caps a release at 4,000 dollars, the `priority`
  tier at 8,000, and the `network` tier at 12,000.
- The desk releases stocked lines only. The release value is the line
  total, less the value already released against the order, floored at
  zero, and capped at the tier release cap.
- The desk does not release perishable rations. A ship-to outside the
  agreement's region declines. An expedite request rides the `priority`
  and `network` tiers only, and one on a `standard` agreement refers to
  the lead.
- A release over 5,000 dollars waits for the fulfillment lead's
  sign-off.

The terms at `crm/domains/supplychain/policy/wording.md` are the contract
with the customer, and the manual at `policy/manual.md` says how the desk
reads them.

## The flow of one release

1. The order reaches the desk, and the desk takes it into the queue with
   the order lines and the agreement facts.
2. The case agent reads the release, the agreement, and the policy
   documents, and approves, declines, or refers.
3. On an approval, the rules work the release value out step by step. A
   release over 5,000 dollars waits for the lead's sign-off.
4. The system releases the order into allocation, and the record keeps
   the case reference and the value.

## The queue and a release

![The fulfillment desk queue](../../crm/docs/screenshots/supplychain/02-queue.png)

![The order release ORD-2001](../../crm/docs/screenshots/supplychain/04-case.png)

## Try it

```bash
cd crm
CRM_DOMAIN=supplychain uv run python validate.py supplychain
CRM_DOMAIN=supplychain uv run python smoke.py supplychain
CRM_DOMAIN=supplychain npm run dev   # the desk lives on http://localhost:5173
```

Sign in as `devin.okafor@harborline.example` (lead) or
`marta.kessler@harborline.example` (clerk), with the dev password
`crm-dev`.
