---
name: self-improving-agent
description: Create or update the self-improving agent that owns a task, run improvement rounds over its prompt artifact, and read its records. Use this skill when a feature-pipeline invocation must satisfy step 8.5, when the user asks to create a self-improving agent for a task, to update the owning agent, to run a round, or to promote a candidate. Gives the decision rule, the commands, the record locations, and the exit codes.
---

# Self-improving agent

The lab keeps one registry of self-improving agents at
`tools/helix/agents.json`. Each agent owns one task domain. Each agent
carries a prompt artifact under improvement, eval cases, and a record
of outcomes, rounds, and promotions under `reports/helix/<agent>/`.
The framework is the vendored Helix copy under `tools/helix/`; its
provenance lives in `tools/helix/VENDOR.md`.

## The create-or-update decision (step 8.5)

Run this decision on every feature-pipeline invocation, before the test
gates. The step runs in fast mode too, and no clause skips it.

1. Read `tools/helix/agents.json`.
2. Derive the task domain from the task's primary surface, as one
   kebab-case word or hyphenated word pair.
3. Examine the registry for an agent whose domain names the same
   surface.
4. When no agent owns the domain, run `create`. When one agent owns it,
   run `update`.
5. When the task's behavior is measurable, add one eval case to the
   agent's `eval_cases.json` beside the update.

The minimum update is two writes: the registry entry or the outcome
record, and the eval case when the task carries one. A docs-only task
records one outcome line with outcome `neutral`.

## Commands

Run the CLI through the helix venv when the command needs the
framework (`round`, `promote`). The other commands run on any
interpreter. Every command exits 0 on success and 2 on an operational
failure, and a failure names one next action. `--json` gives machine
output on every command.

```
python3 tools/helix/helix_lab.py create <id> --domain <domain>
python3 tools/helix/helix_lab.py update <id> --task <slug> --outcome <win|loss|neutral> --ref <git-ref>
tools/helix/.venv/bin/python tools/helix/helix_lab.py round <id>
tools/helix/.venv/bin/python tools/helix/helix_lab.py round <id> --live
tools/helix/.venv/bin/python tools/helix/helix_lab.py promote <id> <candidate-version>
python3 tools/helix/helix_lab.py status --json
python3 tools/helix/helix_lab.py history <id>
```

When the venv is missing, the command names the setup remedy:
`python3 tools/helix_setup/helix_setup.py --repo-root . --install`.

## Reading the results

- `status --json` lists every agent, its domain, and its champion
  version. The champion version is the version the next run serves.
- `history <id>` prints the outcome records, the round summaries, and
  the promotion records. The round summary carries `wins`, `losses`,
  `ties`, `score`, and `promotable`.
- A round summary with `promotable: true` names a candidate the
  operator may promote. Promotion stays a human gate; no command
  promotes without the operator naming the candidate.

## Lanes

- The hermetic default needs no key. A round with no `ZAI_API_KEY`
  runs the scripted judge and makes no network call.
- The live lane needs `ZAI_API_KEY` and `--live`. Every role pins
  glm-5.3-flash. Do not start a live round in the z.ai peak window
  (Monday to Friday, 14:00 to 18:00 SGT).
- The vendor smoke lane runs the upstream suite behind
  `HELIX_VENDOR_E2E=1`. Its exclusions live in `VENDOR.md`.
