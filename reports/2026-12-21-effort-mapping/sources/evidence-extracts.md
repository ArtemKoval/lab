# Evidence extracts for the effort-mapping report

One file per source, quoted exactly as fetched on 2026-12-21. The
quotes back the claims in `reports/2026-12-21-effort-mapping.md`. The
proxy pages were fetched by the verification agents through the live
pages and their markdown alternates; this file pins the quotes.

## docs.z.ai/guides/capabilities/thinking

On the parameter scope:

> `reasoning_effort`: Controls the degree of reasoning within the
> thought chain, and is only supported by `GLM-5.2` and above.

On the available values:

> Available values: `max` (default and recommended, deep inference),
> `high` (enhanced inference), `low` (mild inference, only supported by
> GLM-5.4, GLM-5.3 and GLM-5.3-Flash)

On the plain API path:

> In the API request: For GLM-5.4, GLM-5.3 and GLM-5.3-Flash, only
> `max`, `high` and `low` are supported. Any other input will result in
> an error. For GLM-5.2, the supported options are `max` (default and
> recommended, for deep inference), `xhigh`, `high` (enhanced
> inference), `medium`, `low`, `minimal`, and `none`. Among them, `none`
> or `minimal` indicate that the model stops thinking; `low`/`medium`
> are mapped to `high`; `xhigh` is mapped to `max`.

On the coding plan path:

> In the Coding Plan request: For GLM-5.4, GLM-5.3 and GLM-5.3-Flash,
> `none`, `minimal`, and `low` are mapped to `low`; `medium`, `high` are
> mapped to `high`; `xhigh` and `max` are mapped to `max`. For GLM-5.2,
> `none` or `minimal` indicate that the model stops thinking; `low` /
> `medium` are mapped to `high`; `xhigh` is mapped to `max`.

## docs.z.ai/guides/llm/glm-5.3

> GLM-5.3 always operates with reasoning enabled and supports three
> reasoning effort levels: `low`, `high`, and `max`. Disabling
> reasoning is no longer supported.

Parameter table rows:

> `thinking.type` | `enabled` | `enabled` | Supports reasoning only;
> disabling reasoning is not supported.
> `reasoning_effort` | `low`, `high`, `max` | `max` | `low` –
> Lightweight Reasoning; `high` – Enhanced Reasoning; `max` – Deep
> Reasoning

Migration notice:

> If your application currently uses `thinking.type: "disabled"`,
> please change it to `enabled` and set `reasoning_effort` to `low`
> before updating the model ID to `glm-5.3`. Otherwise, the request
> will fail.

## docs.z.ai/guides/vlm/glm-5.3-flash

> Parameter Settings: Text parameters are consistent with GLM-5.3, with
> support for a 1M-token context window.

> Recommended Settings: `temperature: 1`, `top_p: 0.95`, and
> `reasoning_effort: max`. `thinking.type` only supports `enabled`.

> Now fully available, GLM-5.3-Flash can be used with your preferred
> tools, with 3× the available quota compared with GLM-5.3.
> (GLM-5.3-FlashX is not yet available on the plan)

## docs.z.ai/devpack/overview

> During off-peak hours, model usage is charged at 50% of the standard
> credit rate.

> Peak hours: Monday to Friday, 14:00–18:00 Singapore Standard Time
> (UTC+8).

> Limited-Time Offer: From November 24 to December 24, all usage of
> GLM-5.3-Flash will be charged at 50% of the original quota
> consumption rate, effectively doubling your available quota.

Multiplier table row, with the pre-promotion values struck through on
the page:

> GLM-5.3-Flash (Including MCP for visual understanding) | ~~2.3~~ 1.15
> | ~~0.56~~ 0.28 | ~~8~~ 4

Adjacent rows: GLM-5.3 at 6.9 / 1.7 / 24, GLM-5.4 at 4.6 / 1.1 / 16.

## docs.z.ai/release-notes/new-released

Entry dates on the page: GLM-5.3-Flash 2026-08-26, GLM-5.3 2026-08-18,
GLM-5.2 2026-06-16, GLM-5.1 2026-04-07, GLM-5 2026-02-12, GLM-Image
2026-01-14, GLM-4.7 2025-12-22, GLM-4.6 2025-09-30. No glm-5.4 entry
exists on the page.

## docs.z.ai/guides/llm/glm-5.4

> Parameter Settings: Text parameters are consistent with GLM-5.3, with
> support for a 1M-token context window.

> Recommended Settings: `temperature: 1`, `top_p: 0.95`, and
> `reasoning_effort: max`. `thinking.type` only supports `enabled`.

## code.claude.com/docs/en/model-config

On the levels:

> Effort levels control adaptive reasoning, which lets the model decide
> whether and how much to think on each step based on task complexity.

Level table rows: Fable models carry `low`, `medium`, `high`, `xhigh`,
`max`. Opus 5.5, Sonnet 5.5, Haiku 5.5, Opus 5, Sonnet 5, Opus 4.8, and
Opus 4.7 carry the same five. Opus 4.6 and Sonnet 4.6 carry `low`,
`medium`, `high`, `max`.

On the resolution order:

> Claude Code resolves the session's effort level in this order, taking
> the first that applies: The `CLAUDE_CODE_EFFORT_LEVEL` environment
> variable; A level you pick in the session, such as with `/effort`, the
> `/model` picker, or `applyFlagSettings()`; Launching with `--effort`;
> Your settings: the level you saved for the model or an `effortLevel`
> key.

On the model defaults:

> The model's default effort: Fable 5.2, Opus 5.5, Sonnet 5.5, and
> Haiku 5.5 default to `medium`, and Opus 4.7 defaults to `xhigh`.
> Other models in the effort levels table default to `high`.

On sending no level:

> When Claude Code sends no effort level to a supported model, the
> API's default applies instead of Claude Code's.

On the unsupported-level fallback:

> If you set a level the active model does not support, Claude Code
> falls back to the highest supported level at or below the one you
> set. For example, `xhigh` runs as `high` on Opus 4.6.

On the wire field:

> If a request fails with `API Error: 400 Invalid effort level`, update
> to v2.1.314 or later and restart. If it still fails, remove any
> `output_config.effort` key from `CLAUDE_CODE_EXTRA_BODY`.

## code.claude.com/docs/en/statusline

> `effort.level`: Reasoning effort level set for the session (`low`,
> `medium`, `high`, `xhigh`, or `max`), not one that a skill, a
> subagent, or `ultrathink` set. If you set a level the model doesn't
> support, this shows the level Claude Code ran instead. A level you
> change shows here even before it starts. With a level in
> `CLAUDE_CODE_EFFORT_LEVEL`, this shows that level. Absent when the
> current model does not support the effort parameter

## code.claude.com/docs/en/llm-gateway-protocol

> Claude Code treats an `ANTHROPIC_BASE_URL` gateway as an
> Anthropic-format endpoint and sends it the beta headers and request
> body fields it sends to `api.anthropic.com`.

On gateway aliases:

> Behind an `ANTHROPIC_BASE_URL` gateway, unrecognized model IDs are
> treated as current models that receive `thinking: {"type":
> "adaptive"}` and the full effort ladder.

On drop-on-rejection, from v2.1.310:

> When the upstream rejects `output_config.effort` or its
> `anthropic-beta` value, Claude Code retries once without them and
> omits them on later requests for the same model until Claude Code
> exits.

On the thinking type retry:

> When a 400 says the `thinking.type` value `enabled` or `adaptive` is
> not supported, Claude Code retries once with the other type and keeps
> the thinking field.

## code.claude.com/docs/en/agent-sdk/typescript

> `output_tokens_details` breaks the billed output down by category. It
> currently carries one field, `thinking_tokens: number`.

## Session transcript record, 2026-12-21

Request body fields observed in
`~/.claude/projects/-Users-art-Documents-git-lab/cfcaaaa5-*.jsonl`:

```json
"max_tokens": 32000,
"thinking": {"type": "adaptive", "display": "updates"},
"output_config": {"effort": "xhigh"}
```

The beta list in the same record carries `effort-2025-11-24` and
`thinking-display-updates-2026-08-18` beside the older capabilities.
Response usage rows carry
`"output_tokens_details": {"thinking_tokens": 0}`.

## adr/0011-pin-glm-5-3-flash-on-every-role.md

> Decision: Pin glm-5.3-flash on every role in `tools/dspy_gate/
> gates.yaml`.

The context line of the same ADR records an earlier guide warning:
"thinking plus low temperature loops, and that flash runs with thinking
disabled". `tools/dspy_gate/gates.yaml` pins `thinking: disabled` per
role today.
