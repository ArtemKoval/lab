# How Claude Code effort levels map to glm-5.3-flash effort levels

Date: 2026-12-21. Confidence labels: observed, derived, inferred.

## Question

How do the Claude Code effort levels map to the glm-5.3-flash effort
levels on the z.ai serving path this lab uses?

## Verdict

The z.ai coding plan gateway accepts every Claude Code effort level for
glm-5.3-flash and never rejects one. The served model answers at a depth
that tracks a collapsed ladder, and the collapse matches the documented
coding plan map only in part:

| Claude Code effort | Documented plan target | Measured depth band |
| --- | --- | --- |
| `low` | `low` | low |
| `medium` | `high` | between `low` and `high`, far below `high` |
| `high` | `high` | high |
| `xhigh` | `max` | max band |
| `max` | `max` | max band |
| no effort sent | API default | between `high` and `max` |

Measured depth on one fixed prompt, two rounds per level, stands in the
findings table below. The documented collapse holds for `xhigh` and
`max`, and does not hold for `medium`: `medium` produces a
quarter to a third of the thinking text `high` produces on the same
prompt.
[confidence: observed for the measurements, derived for the comparison
against the docs]

## Method

1. Read the repo surfaces that carry effort logic:
   `tools/session_statusline/session_statusline.py`, its tests, its
   README, the capability spec, and the archived change
   `openspec/changes/archive/2026-11-11-improve-session-statusline/`.
2. Read the session transcripts under `~/.claude/projects/` for the
   request shape that Claude Code sends to z.ai.
3. Read the z.ai docs pages and the Claude Code docs pages listed in the
   sources section, fetched on 2026-12-21.
4. Run live probes through the coding plan endpoint. The probe sends
   one fixed request per case in the Claude Code wire shape, and reads
   the credit pools around each request. Two sweeps ran on 2026-12-21
   between 09:52 and 10:00 UTC:
   - sweep 1: eight cases at `max_tokens` 1024, one round. The cases
     add `minimal` and the unsupported value `turbo`.
   - sweep 2: six cases at `max_tokens` 4096, two rounds per case.
   A third probe ran two single requests against the `thinking.type`
   field: one with `disabled`, one adaptive baseline. The probe script
   and the three result files sit in
   `reports/2026-12-21-effort-mapping/`. The quoted evidence extracts
   of every cited source sit in
   `reports/2026-12-21-effort-mapping/sources/`.
5. Three verification agents re-read the primary sources and the repo
   after the draft. They confirmed the 22 claims of the verification
   brief, with quotes for each, and returned the new facts that this
   report includes.

## The Claude Code side

- Claude Code names five effort levels: `low`, `medium`, `high`, `xhigh`,
  `max`. [confidence: observed, Claude Code model-config docs]
- Effort controls adaptive reasoning. The model decides per step whether
  and how much it thinks. A higher level buys deeper reasoning at the
  cost of latency and tokens. [confidence: observed, model-config docs]
- The session effort level resolves in this order: the
  `CLAUDE_CODE_EFFORT_LEVEL` environment variable, a level the user
  picks in the session, the `--effort` flag, the settings files, the
  organization default, and the model default. The model defaults sit at
  `medium` for the current Claude model generations, at `xhigh` for
  Opus 4.7, and at `high` for the other listed models.
  [confidence: observed, model-config docs]
- On the wire, Claude Code sends the level in `output_config.effort`,
  with `thinking: {"type": "adaptive", "display": "updates"}` and the
  beta capability `effort-2025-11-24`. The adaptive thinking field
  carries no beta header of its own. The effort field pairs with its
  beta capability. [confidence: observed, transcript records of
  2026-12-21 request bodies and the gateway protocol docs]
- The responses carry `usage.output_tokens_details.thinking_tokens`, so
  the thinking depth per request is measurable in Claude Code sessions.
  The Agent SDK documents the field as the per-category breakdown of
  billed output, with `thinking_tokens` its only field today.
  [confidence: observed, transcript records and Agent SDK docs]
- The status line payload carries `effort.level` with one of the five
  levels, and no skill, subagent, or `ultrathink` per-turn raise shows
  there. [confidence: observed, statusline docs]
- With `CLAUDE_CODE_EFFORT_LEVEL=auto`, Claude Code sends no effort level
  at all, and the API default applies.
  [confidence: observed, model-config docs]
- A level the active model does not support uses the highest supported
  level at or below it, before the request leaves the client.
  [confidence: observed, model-config docs]

This session reads `effortLevel: "high"` in the user settings file, and
the wire records show `output_config.effort: "xhigh"`. The session level
outranks the settings default in the resolution order.
[confidence: observed]

## The proxy path

Claude Code sends its requests to z.ai through `ANTHROPIC_BASE_URL`, and the
`llm-gateway-protocol` page names the contract for exactly that shape:

- Claude Code treats such a gateway as an Anthropic-format endpoint and
  sends it the same beta headers and body fields it sends to Anthropic.
  The duty to forward them sits with the gateway.
  [confidence: observed, gateway protocol docs]
- A model ID the gateway does not recognize still receives
  `thinking: {"type": "adaptive"}` and the full effort ladder.
  glm-5.3-flash is exactly such an alias. [confidence: observed,
  gateway protocol docs]
- From Claude Code v2.1.310, a rejection of `output_config.effort` or
  its beta value makes Claude Code retry once without them, and omit
  them for that model until the process exits. A rejection of the
  `thinking.type` value makes it retry once with the other value.
  [confidence: observed, gateway protocol docs]
- Consequence for this lab: a z.ai-side rejection of an effort value
  would never surface as an error. It would surface as a silent drop to
  the API default. No rejection appeared in any probe, so the ladder
  travels intact today. [confidence: derived]

## The z.ai side

- glm-5.3-flash accepts three reasoning effort levels: `low` ("mild
  inference" on the thinking page, "Lightweight Reasoning" on the model
  page), `high` (Enhanced Reasoning), and `max` (Deep Reasoning). The
  default is `max`. Reasoning stays on. The model family no longer
  supports a no-think mode. [confidence: observed, GLM-5.3 and
  GLM-5.3-flash model docs]
- On the plain API (`/api/paas/v4/chat/completions`, parameter
  `reasoning_effort`), the GLM-5.3 family rejects every value outside
  `low`, `high`, `max` with an error. The parameter exists only on
  GLM-5.2 and above, so no model below GLM-5.2 takes an effort ladder
  at all. [confidence: observed, thinking docs]
- On the coding plan path, the docs describe a mapping instead
  of a rejection. The values `none`, `minimal`, and `low` map to `low`.
  The values `medium` and `high` map to `high`. The values `xhigh` and
  `max` map to `max`. The page does
  not name the layer the mapping sits in, and attaches no behavioral,
  validation, or quota statement to it. [confidence: observed, thinking
  docs, coding plan section]
- GLM-5.2 behaves differently. It accepts all seven levels and maps
  them itself: `none` and `minimal` stop thinking, `low` and `medium`
  map to `high`, `xhigh` maps to `max`. [confidence: observed]
- glm-5.4 sits under the same coding plan map as GLM-5.3-flash on the
  same page. The release notes carry no glm-5.4 entry yet.
  [confidence: observed, thinking docs and release notes]
- The coding plan bills credits per request, at the standard rate in
  peak hours and at 50 percent otherwise. Peak hours are Monday to
  Friday, 14:00 to 18:00 Singapore time. The flash promotion halves
  quota consumption from November 24 to December 24. The page names no
  year for that window. The plan credit multiplier table shows flash at
  1.15 per input token, 0.28 per cached input token, and 4 per output
  token. The same table shows 6.9, 1.7, and 24 for GLM-5.3.
  [confidence: observed, devpack docs]

## Probe results

The probe uses the same endpoint and request body fields Claude Code
uses: `output_config.effort`, adaptive thinking, the beta list, and a
fixed 54-token reasoning prompt. Sweep 1 probed eight cases, sweep 2
re-ran six of them twice at a higher token cap. Both sweeps ran around
the end of the peak window, so the latency numbers carry peak-hour
congestion.

Sweep 2, two rounds per level, thinking text in characters and output
tokens per response:

| Case | Round | Thinking chars | Output tokens | Latency s | Stop |
| --- | --- | --- | --- | --- | --- |
| no effort | 1 | 1109 | 1092 | 14.3 | end_turn |
| no effort | 2 | 894 | 1027 | 10.6 | end_turn |
| low | 1 | 159 | 394 | 7.0 | end_turn |
| low | 2 | 172 | 331 | 4.2 | end_turn |
| medium | 1 | 210 | 551 | 5.9 | end_turn |
| medium | 2 | 276 | 608 | 5.8 | end_turn |
| high | 1 | 935 | 917 | 8.7 | end_turn |
| high | 2 | 850 | 885 | 8.7 | end_turn |
| xhigh | 1 | 1167 | 1060 | 11.7 | end_turn |
| xhigh | 2 | 1088 | 975 | 9.0 | end_turn |
| max | 1 | 1171 | 1077 | 9.4 | end_turn |
| max | 2 | 1130 | 991 | 9.2 | end_turn |

Findings:

- F1. The gateway accepts every level on the coding plan path, including
  `minimal` and the value `turbo` that no model supports. No case
  errored. The plain API rejects the same values. [confidence: observed,
  sweep 1]
- F2. The depth ladder replicates across rounds: `low` at 159 to 172
  thinking characters, `medium` at 210 to 276, `high` at 850 to 935,
  `xhigh` at 1088 to 1167, `max` at 1130 to 1171. The round-to-round
  spread of `medium` reaches 27 percent of its midpoint. The spreads of
  the other levels stay under 10 percent. The gap between `low` and
  `medium` measures about one medium spread wide. The gap between
  `medium` and `high` measures about eight medium spreads wide. The
  separation from `high` is therefore decisive, and the separation from
  `low` is weak. [confidence: observed, sweep 2]
- F3. `medium` does not behave like `high`. Its thinking text runs at
  a quarter to a third of the `high` volume, in both rounds, and closer
  to `low` than to `high`. The documented "medium maps to high" does not
  describe the served depth on this path. The mapping in the docs
  probably names request handling or quota accounting, not model
  behavior. [confidence: observed for the measurement, inferred for the
  mechanism]
- F4. `xhigh` and `max` behave the same within noise, 1088 to 1167
  against 1130 to 1171 characters. The documented `xhigh` to `max`
  collapse holds in the served depth. [confidence: observed, sweep 2]
- F5. The no-effort control lands between `high` and `max`, at 894 to
  1109 characters, and below `max` in both rounds. The API default on
  this path is not observably the documented model default `max`.
  [confidence: observed for the measurement]
- F6. The unsupported value `turbo` returned a deep answer in the
  `high` band, truncated at the 1024 token cap. An unknown level fails
  nothing and clamps to nothing low. It behaves like a deep band,
  consistent with a fallback to the model default. [confidence:
  observed, one sample, sweep 1]
- F7. The probe responses carried no
  `usage.output_tokens_details.thinking_tokens` field. The gateway
  ignores the in-body beta list the probe mirrors, or strips that
  detail outside Claude Code. The probe measured depth through
  thinking-block characters instead. [confidence: observed]
- F8. The credit pools moved 0 or 1 credit per small request, in both
  pools, with no level ordering. The pool counters lag and round. The
  flash credit multipliers put one small request at a fraction of a
  credit. The sweeps therefore cannot rank the levels by cost. The
  total spend of both sweeps sits in the single digits of credits.
  [confidence: observed]
- F9. The request field `thinking.type: "disabled"` comes back accepted
  on the plan path, and the model still emits a thinking block. The
  committed third probe read 197 thinking characters for the disabled
  request against 89 for the adaptive baseline at the same settings.
  The disable is a silent no-op for glm-5.3-flash on this path today.
  The migration notice that promises a failure for a disabled request
  attaches to the plain API path. The probe did not test that path.
  [confidence: observed for the probe result, derived for the notice
  scope, results3.json]

## The mapping chain

1. Claude Code resolves one of five session levels and sends it as
   `output_config.effort`. [confidence: observed]
2. The gateway contract makes the forwarding duty the gateway's, and
   Claude Code silently drops the field only on a rejection. No
   rejection occurs on this path. [confidence: observed and derived]
3. The coding plan gateway accepts every value without an error.
   [confidence: observed, probe]
4. The served depth follows the ladder `low`, then `medium`, then
   `high`, then `xhigh` and `max` together. [confidence: observed]
5. The documented map matches that ladder for `low`, `high`, `xhigh`,
   and `max`, and mismatches it for `medium`, where the docs promise
   the `high` band and the model runs a distinct band near `low`.
   [confidence: derived]
6. The repo table `CODING_PLAN_EFFORT` in
   `tools/session_statusline/session_statusline.py` mirrors the
   documented map, the capability spec pins the same rows, and 14 tests
   hold them. The status line names the plan band, not the measured
   depth. Its display contract is the docs, and the docs and the served
   depth disagree for `medium`. [confidence: observed]

## Practical consequences

- A session at `xhigh` and a session at `max` cost the same depth on
  glm-5.3-flash. Pick `xhigh` when both look available. `max` buys
  nothing on this model.
- `medium` is a real fuel-saving band on this path. It runs well below
  `high` in depth and latency, closer to `low` with more headroom than
  `low`.
- The plain API differs from the plan gateway: the plain API rejects
  `medium` and `xhigh` for GLM-5.3-family models, the plan gateway
  accepts everything. A script that moves between the two paths needs
  to pre-collapse the ladder for the plain API only.
- The status line effort block shows the documented plan band. For
  `medium` it names a band the served model does not run. The table is
  display-only, nothing in the harness branches on it. A candidate
  follow-up annotates the `medium` row or cites the probe in the
  README limits section. The change would touch the capability spec
  and its 14 pinned tests, since the spec carries the same rows.
- The `gates.yaml` pin `thinking: disabled` (ADR 0011) is a silent
  no-op on the plan path today. The dspy-gate requests run with
  thinking on regardless of the pin. ADR 0011's premise about flash
  and thinking no longer describes the serving behavior. The ADR rule
  makes a superseding ADR the remedy, not an edit.
- The vendored Helix ladder in
  `tools/helix/helix/metacognition/ladders.py` carries the same seven
  rungs and sends `reasoning_effort` downstream, and
  `tools/helix/helix/eval/effort.py` already implements an effort sweep
  harness. A future re-run of this research on another GLM model can
  reuse that harness instead of the report probe.

## Sources

Fetched on 2026-12-21:

- z.ai thinking docs: docs.z.ai/guides/capabilities/thinking
- z.ai GLM-5.3 model page: docs.z.ai/guides/llm/glm-5.3
- z.ai GLM-5.3-flash model page: docs.z.ai/guides/vlm/glm-5.3-flash
- z.ai devpack overview: docs.z.ai/devpack/overview
- z.ai release notes: docs.z.ai/release-notes/new-released
- z.ai GLM-5.4 model page: docs.z.ai/guides/llm/glm-5.4
- Claude Code model config: code.claude.com/docs/en/model-config
- Claude Code status line: code.claude.com/docs/en/statusline
- Claude Code gateway protocol: code.claude.com/docs/en/llm-gateway-protocol
- Claude Code Agent SDK Usage type: code.claude.com/docs/en/agent-sdk/typescript
- Session transcripts under `~/.claude/projects/-Users-art-Documents-git-lab/`
- `tools/session_statusline/session_statusline.py`, `CODING_PLAN_EFFORT`
- `openspec/specs/session-statusline/spec.md`
- `openspec/changes/archive/2026-11-11-improve-session-statusline/`
- `adr/0011-pin-glm-5-3-flash-on-every-role.md`, `tools/dspy_gate/gates.yaml`
- `tools/helix/helix/metacognition/ladders.py`,
  `tools/helix/helix/eval/effort.py`
- Handover issue 214 in this repository

Probe artifacts:

- `reports/2026-12-21-effort-mapping/probe_effort.py`
- `reports/2026-12-21-effort-mapping/results.json` (sweep 1)
- `reports/2026-12-21-effort-mapping/results2.json` (sweep 2)
- `reports/2026-12-21-effort-mapping/results3.json` (thinking probe)
- `reports/2026-12-21-effort-mapping/sources/evidence-extracts.md`
  (quoted excerpts of every cited source, fetched 2026-12-21)

## Limitations

- The docs pages change without notice. The mapping quote is a
  point-in-time claim. [limitation]
- The probe runs small non-streaming requests. Claude Code sends
  streaming requests. A gateway difference between the two shapes stays
  invisible to this probe. [limitation]
- The probe measures one prompt per level. Prompt content moves adaptive
  thinking, so the bands describe this task only. The two rounds agree,
  which bounds the sampling noise, but no second prompt tests the band
  shape. [limitation]
- Both sweeps ran inside or at the edge of the z.ai peak window, so the
  latency numbers carry peak congestion. The band ordering is far above
  that noise. [limitation]
- The credit pool counters lag and round, so the per-request deltas of
  0 or 1 credit carry no level ordering. [limitation]
- The probe sends the beta list in the request body, the way the
  transcript records show. Claude Code may also send it as a header.
  The missing `thinking_tokens` field suggests the gateway reads
  headers the probe did not send. [limitation]
- The `turbo` case and the `thinking.type` probe carry one sample each.
  Their conclusions hold until a second sample says otherwise.
  [limitation]
- Sweep 1 ran at the 1024 token cap, and its `high`, `max`, and `turbo`
  rows stopped at `max_tokens`. The sweep 1 thinking counts of those
  rows are truncated, and finding F6 compares a truncated response
  against complete ones. [limitation]
- The three result files come from two script revisions. `results.json`
  predates the `run` and `captured_at` fields, and `results2.json`
  predates `captured_at`. Only `results3.json` carries the full current
  shape. [limitation]

## Open unknowns

- What layer does the documented coding plan map sit in: request
  validation, quota accounting, or model behavior? The probe shows it
  is not a full model-behavior map, because `medium` runs a band of its
  own. Status: open. Next probe: repeat sweep 2 with three different
  prompts to test whether the `medium` band holds across tasks.
- What effort does the gateway apply when the request carries no effort
  level? The control lands below `max` in both rounds. Status: open.
  Next probe: pair the control with an explicit `high` and an explicit
  `max` on a harder prompt, where the bands separate wider.
- Does an unknown effort value resolve to `max`, or to another band?
  The `turbo` case ran deep once. Status: open. Next probe: rerun the
  `turbo` case in a sweep 2 shape with two rounds and the higher cap.
- Does the plain API reject a `thinking.type: "disabled"` request for
  GLM-5.3-family models, as the migration notice promises? The probe
  tested the plan path only, where the disable is a silent no-op.
  Status: open. Next probe: one request to
  `api/paas/v4/chat/completions` with a pay-as-you-go key. The coding
  plan key cannot serve that path, so the probe waits for such a key.
- Does the depth band shape hold on a second prompt? Status: open.
  Same probe as the first unknown.
- Do the credit pools price the levels differently at a scale the
  counter can see? Status: open. Next probe: the `burn` shape of the
  routing audit with an effort field, at the user's agreement, since it
  spends tens of credits.
