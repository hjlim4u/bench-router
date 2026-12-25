---
title: >-
  Anthropic effort is model-specific
category: references
tags: [source, reasoning, coding]
sources: ["url:https://platform.claude.com/docs/en/build-with-claude/effort"]
created: 2026-10-19T01:52:29Z
updated: 2026-12-23T02:46:30Z
as_of: 2026-12-23
summary: >-
  Claude 5.6 effort defaults and model-specific calibration, with earlier model guidance retained historically.
provenance:
  extracted: 1.0
  inferred: 0.0
  ambiguous: 0.0
base_confidence: 0.42
lifecycle: draft
lifecycle_changed: 2026-10-19
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-10-19-anthropic-effort|2026-10-19-anthropic-effort]]"
  - "[[_raw/_archived/2026-10-24-anthropic-effort|2026-10-24-anthropic-effort]]"
  - "[[_raw/_archived/2026-11-13-anthropic-effort|2026-11-13-anthropic-effort]]"
  - "[[_raw/_archived/2026-11-26-anthropic-effort|2026-11-26-anthropic-effort]]"
  - "[[_raw/_archived/2026-12-17-anthropic-effort|2026-12-17-anthropic-effort]]"
  - "[[_raw/_archived/2026-12-23-anthropic-effort|2026-12-23-anthropic-effort]]"
---

# Anthropic effort is model-specific

Claude's effort setting influences text, tool-call, and thinking token use. The API field is `output_config.effort`; this does not establish the equivalent switch in an agent CLI.

Historical 2026-10-24 quotation:

> Most Claude models default to high effort, spending as many tokens as needed for excellent results; Claude Opus 5.5 and Claude Haiku 5.5 default to medium.

> The per-model recommendations that follow override this table where they differ.


## Current guidance — checked 2026-12-23

Opus 5.6 and Sonnet 5.6 each support low, medium, high, xhigh and max; both start at medium. Anthropic recommends evaluating levels on the actual workload. For Sonnet, low checks less, and high or xhigh should be tried before max when medium falls short. These levels are calibrated differently from their 5.5 predecessors. For Haiku 5.5 at `xhigh` or `max`, Anthropic now recommends comparing with Sonnet 5.6. Earlier sections below describe historical captures. ^[extracted]

## Per-model recommendations as of 2026-10-24 (verbatim)

| Model | Recommendation |
|---|---|
| Fable 5.1 | **Start with `high`, the default.** Step up to `xhigh` or `max` for the most capability-sensitive agentic and coding work, and step down to `medium` or `low` for routine or latency-sensitive work once your evals show quality holds. |
| Opus 5.5 | Claude Opus 5.5 supports all five effort levels, and `medium` is the default. Run an effort sweep on your own evals rather than carrying settings over from an earlier model, and set a large `max_tokens` at the higher levels |
| Sonnet 5.5 | Start with `high` unless your workload is agentic or latency-sensitive. For agentic coding and multistep tool use, start with `medium` for well-specified tasks and move to `high` for harder or longer ones. For chat and other latency-sensitive work, start with `medium` or `low`. Use `xhigh` or `max` only where your evals show a quality gain. |
| Haiku 5.5 | **Start with `medium`** for most work, including agentic coding. Use `low`, the cheapest and fastest level, for chat, short tool tasks, and simple, high-volume requests. Use `high` for knowledge work, longer agent tasks, and strict instruction following. Use `xhigh` or `max` only where your evals show a quality gain, and compare them with Claude Sonnet 5.5 on performance, cost, and speed. |

For Sonnet 5.5 and Haiku 5.5, `xhigh` and `max` are conditional on measured quality gains. For Fable 5.1 they are a step up from the `high` starting point.

## Limits

Model-specific recommendations take precedence over the general table. Support and defaults vary by model/version. Higher effort needs sufficient output budget, which also includes thinking.

> In long agent prompts, the model is more likely to skip a search, stop early, or skip a check at `low`.

(Haiku 5.5 section.)

## Related

- [[references/sources/anthropic-model-selection]]
- [[concepts/model-effort-selection]]
- [[concepts/facets/agent_signal]]

## Historical guidance — checked 2026-12-17

The 2026-12-17 capture (`_raw/_archived/2026-12-17-anthropic-effort.md`) differs from 2026-11-26 in two places, neither of which changes an effort recommendation or default: ^[extracted]

- A Rust SDK example (`EffortLevel::Medium` on `Model::ClaudeOpus5_5`) is added to the code samples.
- In the Managed Agents availability table, the single "Claude API, Claude Platform on AWS" row is split into three rows: Claude API (all listed models), Amazon Bedrock (Fable 5.1, Mythos 5.1, Fable 5, Mythos 5, Opus 5.5, Opus 5, Sonnet 5.5, Sonnet 5, Haiku 5.5, Opus 4.8, Opus 4.7), and Claude Platform on AWS (no Mythos models).

The per-model guidance in the 2026-11-26 section below still applies. ^[extracted]

## Historical guidance — checked 2026-11-26

Full per-model effort recommendations recovered from the `.md` endpoint (`platform.claude.com/docs/en/build-with-claude/effort.md`) confirm five supported levels (`low`, `medium`, `high`, `xhigh`, `max`) across all current Claude 5/5.2/5.5 models: ^[extracted]

- **Claude Fable 5.2 & Mythos 5.2**: Supports all five levels; API default is `high` (where most capability gain already resides). Adaptive thinking is always on. Step up to `xhigh` for the hardest long-running coding and agentic work where evals show a gain; step down to `medium` or `low` if evals hold; reserve `max` for measuring the model's ceiling or rare unconstrained tasks. Re-run effort sweeps rather than carrying over Fable 5.1 settings, set a large `max_tokens` at `high`+, and prompt explicitly for reply length/tone because effort barely changes reply length.
- **Claude Opus 5.5**: Supports all five levels with `medium` as default (one level lower than Opus 5's `high`). Adaptive thinking is always on and cannot be disabled (`thinking: {"type": "disabled"}` returns HTTP 400 at every effort level). Set a large `max_tokens` at `xhigh` or `max`.
- **Claude Sonnet 5.5**: Supports all five levels with `high` as default. For agentic coding and multistep tool use, start at `medium` for well-specified tasks and `high` for harder/longer ones (setting `max_tokens` to 128,000 with streaming). To respond without thinking up front, send `thinking: {"type": "between_tools"}` (not `"disabled"`) at `low`, `medium`, or `high`; at `xhigh` or `max`, `between_tools` returns HTTP 400.
- **Claude Haiku 5.5**: Supports all five levels with `medium` as default. At `low` on long agent prompts, the model is more likely to skip a search, stop early, or skip a check. Supports `thinking: {"type": "disabled"}` at `high` or below (returns HTTP 400 at `xhigh` or `max`).
- **Mid-conversation per-message effort**: Fable 5.2, Mythos 5.2, Opus 5.5, Sonnet 5.5, and Haiku 5.5 all support changing `output_config.effort` per message while preserving the prompt cache (except when `between_tools` on Sonnet 5.5 or `disabled` thinking on Haiku 5.5 is active, which returns HTTP 400 on mid-conversation effort change).

## Historical guidance — checked 2026-11-13

The new effort-page extraction omits model-specific recommendation tabs. It establishes supported effort levels but cannot refresh those tab recommendations. The Fable 5.2 prompting capture independently supplies the missing calibration: start at high; low suits quick, well-specified or high-volume work; medium suits interactive coding, chat and everyday knowledge work. Use xhigh only for the hardest long-running work with measured gains. Reserve max for ceiling measurement or rare tasks unconstrained by time and tokens, particularly open-ended science and mathematics. Re-run effort sweeps instead of inheriting 5.1 settings. Earlier per-model tables below retain their original dates; absence from the extracted text is not evidence of changed recommendations.

Related: [[concepts/model-effort-selection]], [[synthesis/vendor-guided-model-selection]].

## Sources

- [[_raw/_archived/2026-10-24-anthropic-effort]] — verbatim per-model excerpts.
- [[_raw/_archived/2026-10-19-anthropic-effort]] — earlier bounded excerpt and canonical origin.

- [[_raw/_archived/2026-11-13-anthropic-effort]] — 2026-11-13 capture; extraction limitations are recorded in its frontmatter.
- [[_raw/_archived/2026-11-26-anthropic-effort]] — 2026-11-26 full Markdown capture including per-model recommendations for Fable 5.2, Mythos 5.2, Opus 5.5, Sonnet 5.5, and Haiku 5.5.
- [[_raw/_archived/2026-12-17-anthropic-effort]] — 2026-12-17 full Markdown capture; Rust example and Managed Agents platform rows only, recommendations unchanged.

- [[_raw/_archived/2026-12-23-anthropic-effort]] — complete 2026-12-23 guide capture.
