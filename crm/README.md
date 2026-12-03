# crm

A CRM engine with domain packs. The engine runs a backoffice queue. AI case
workers read each case and decide it against the policy documents. A human
signs off large awards, and then the engine pays them. The packs under
`crm/domains/` hold the words, the rules, and the seed data of each domain:
`insurance/` (a fictional travel insurer), `helpdesk/` (FastFix IT support),
`opsdemo/` (Nimbus OpsDesk), `library/` (Northgate Public Library, whose
loan desk works loan requests against the membership rules), `garage/`
(AutoFix Vehicle Repair, whose repair desk routes jobs to garages and
authorizes the repair against the service agreement rules), and
`supplychain/` (Harborline Outfitters, whose fulfillment desk releases
customer orders into allocation against the fulfillment terms). The
`crm-onboard-domain` skill onboards a new domain from a free-form
description. `CRM_DOMAIN` names the active pack; the default is insurance.

The project ports the week one milestones of `github.com/ed-donner/undercover`.
The engine carries generic names: case, contract, award, worker, decision.
The pack keeps the insurance wording in its content. `port/` holds the tool
that ports the next upstream milestones.

## Launch

One skill per way to run the stack. Each skill ends with the addresses to
visit and the sign-in to use.

| Where | Skill | What it does |
| --- | --- | --- |
| Locally | **`crm-setup`** | Installs uv, the Python and Node sets, seeds the database, and starts backend, agent, auth, and dashboard |
| Devcontainer, with the AWS wiring on floci | **`crm-local-aws`** | Adds Docker to the container, starts the floci emulator, registers the runtime, points the variables at it, and proves the invoke path |
| A real AWS account | **`crm-aws-rollout`** | Reviews the account's readiness, deploys the backend and the runtimes in order, and tears them back down |
| Locally or in the devcontainer, headed e2e | **`crm-app`** | Runs the full Playwright suite headed (`npm run e2e -- --headed`); the suite starts its own stack with stand-ins |

## Visit after launch

| Address | What runs there |
| --- | --- |
| `http://localhost:5173` | The dashboard — the queue, cases, scoreboard, settings |
| `http://localhost:8000/api/health` | The backend's health check |
| `http://127.0.0.1:8080` | The agent's service |
| `http://127.0.0.1:8081` | The copilot |
| `http://127.0.0.1:8006/mcp` | The context server |
| `http://127.0.0.1:8004` | The dev auth service |
| `http://localhost:4566/_floci/health` | The emulator (only when floci runs) |
| `http://localhost:3000` | Langfuse, the trace store (only when the compose profile `langfuse` runs) |

**Sign in** at the dashboard with any worker email of the active pack and the
dev password `crm-dev` (`AUTH_DEV_PASSWORD`). Insurance: `dana.whitfield@undercover.example`
can approve over the limit; `marcus.oyelaran@undercover.example` cannot.
Helpdesk: `priya.nair@fastfix.example` (lead), `marcus.bell@fastfix.example`
(agent). Library: `rosa.meridian@northgate.example` (lead),
`iris.bonnell@northgate.example` (desk). The e2e suite signs in by itself
with its own password and needs no manual login.

## Run it

You need Python 3.12 or newer, Node 22 or newer, and uv.

```bash
uv sync && npm install
cp .env.example .env   # the key is optional
npm run seed           # build crm.db from the active pack
npm run dev            # backend on 8000, dashboard on 5173
```

With Docker, the compose profile `langfuse` starts the trace store beside
the emulator, and the `crm-setup` skill carries the steps that seed its
keys into `.env`. Without it, the engine runs with no tracing.
### Demo on the public address

`crm/deploy/demo_up.sh` runs the whole stack for a demo: the floci emulator,
the wiring gate, the library pack, and every port bound for the web. It takes
`--host ADDR` and `--emulator`. `crm/deploy/demo_down.sh` tears it down and
closes the ports. `crm/docs/demo_runbook.md` is the demo script, with the
click path and the code tour.


Work one case with the agent on the command line:

```bash
uv run -m agent CLM-1001
```

The `OPENROUTER_API_KEY` variable names no key in a fresh clone. The tests
and the e2e never call a model. A dev run without a key fails on the first
decision. Put a key in `.env` to work real cases.

## Examine it

```bash
npm run check   # ruff, pyright, pytest, prettier, eslint, tsc, vitest, e2e
CRM_DOMAIN=library npx playwright test   # the loan desk flow on the library pack
CRM_DOMAIN=garage npx playwright test    # the repair desk flow on the garage pack
CRM_DOMAIN=supplychain npx playwright test   # the fulfillment desk flow on the supplychain pack
CRM_VISION_E2E=1 CRM_DOMAIN=supplychain npx playwright test   # the pack flow plus the vision lane, with ZAI_API_KEY set
uv run python validate.py library        # the pack validator, from crm/
uv run python smoke.py library           # the pack smoke run, from crm/
```

The Python suite is hermetic: a stub model stands in for OpenRouter, and
every test gets its own seeded SQLite file. The e2e specs start their own
backend and dashboard on their own ports and post decisions through the
API, so they need no model either.

## Layout

| Path | What it holds |
| --- | --- |
| `backend/` | The FastAPI app, the database, and the seed |
| `agent/` | The harness, the tools, and the stub model |
| `dashboard/` | The React queue and case pages |
| `e2e/` | The Playwright specs and helpers |
| `domains/insurance/` | The first domain pack |
| `domains/library/` | The Northgate Public Library loan desk pack |
| `domains/garage/` | The AutoFix Vehicle Repair repair desk pack |
| `domains/supplychain/` | The Harborline Outfitters fulfillment desk pack |
| `domains/loader.py` | The one seam between the engine and the packs |
| `docs/` | The product documents |
| `port/` | The upstream port tool |
| `.devcontainer/` | The dev container |

## Documents

`docs/BRIEF.md` states what the product does. `docs/HARNESS.md` states how
the agent works the queue. `docs/PROCESS.md` gives the commands and the
rules of work. `docs/TECH_STACK.md` names the stack. `docs/STATUS.md`
tracks the state of the port. The full behavior specs live in the
repository root under `openspec/specs/`.
