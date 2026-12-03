# Screenshots

Two walks carry the screenshots: the loan desk flow of the library pack
by `crm/e2e/wiki_flow.spec.ts`, and the fulfillment desk flow of the
supplychain pack by `crm/e2e/supplychain_flow.spec.ts`. Both run with
`WIKI_SHOTS_DIR` set, with no key and no model call. The library dispatch
walk carries its own gate (`WIKI_FLOW_FULL=1`), because the agent
stand-in flow it drives fails on the current host on the clean tree too;
the missing steps land when that environment issue is fixed.

## The supplychain steps

The walk runs on the supplychain pack (`CRM_DOMAIN=supplychain`), with
the sign-in, the queue, one order release, the scoreboard, and the
settings.

| Step | Shot |
| --- | --- |
| The queue, waiting | [02-queue.png](../../crm/docs/screenshots/supplychain/02-queue.png) |
| The order release | [04-case.png](../../crm/docs/screenshots/supplychain/04-case.png) |
| The scoreboard | [08-scoreboard.png](../../crm/docs/screenshots/supplychain/08-scoreboard.png) |
| The settings, with the pack limit | [09-settings.png](../../crm/docs/screenshots/supplychain/09-settings.png) |

## The library steps

The walk runs on the library pack (`CRM_DOMAIN=library`), on the devcontainer
stack that `crm/local-up.sh` brings up.

| Step | Shot |
| --- | --- |
| The queue, waiting | [02-queue.png](../../crm/docs/screenshots/02-queue.png) |
| The dispatch, running | [03-dispatch-running.png](../../crm/docs/screenshots/03-dispatch-running.png) |
| The scoreboard | [08-scoreboard.png](../../crm/docs/screenshots/08-scoreboard.png) |
| The settings, with the pack limit | [09-settings.png](../../crm/docs/screenshots/09-settings.png) |

## The queue

![The loan desk queue](../../crm/docs/screenshots/02-queue.png)

## The dispatch running

![The dispatch at work](../../crm/docs/screenshots/03-dispatch-running.png)

## The scoreboard

![The scoreboard](../../crm/docs/screenshots/08-scoreboard.png)

## The settings

![The settings page](../../crm/docs/screenshots/09-settings.png)
