---
title: >-
  Google Gemini thinking by workload
category: references
tags: [source, reasoning, agentic]
sources: ["url:https://ai.google.dev/gemini-api/docs/thinking"]
created: 2026-10-19T01:52:29Z
updated: 2026-12-23T05:13:47Z
as_of: 2026-12-23
summary: >-
  Thinking levels for Gemini Helium, Neon, Carbon and earlier models.
provenance:
  extracted: 1.0
  inferred: 0.0
  ambiguous: 0.0
base_confidence: 0.42
lifecycle: draft
lifecycle_changed: 2026-10-19
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-10-19-google-gemini-thinking|2026-10-19-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-11-13-google-gemini-thinking|2026-11-13-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-11-26-google-gemini-thinking|2026-11-26-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-12-04-google-gemini-thinking|2026-12-04-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-thinking|2026-12-17-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-12-23-google-gemini-thinking|2026-12-23-google-gemini-thinking]]"
---

# Google Gemini thinking by workload

The official guide describes dynamic thinking that adjusts reasoning to request complexity, with a configurable `thinking_level`.


## Current guidance — checked 2026-12-23

Helium supports `minimal`, `low`, `medium`, `high`, and `xhigh`; its default is `high`. Hydrogen and Neon support `low` through `xhigh`; Carbon defaults to `medium` and supports `low`, `medium`, and `high`. Evaluate levels and reserve `xhigh` for hard multi-step work when `high` falls short. ^[extracted]

## Historical workload guidance — 2026-10-19

| Workload | Starting advice, paraphrased |
|---|---|
| Fact lookup or classification | Use `minimal` or `low`, where supported |
| Concept comparison or ordinary creative reasoning | Use the model's default |
| Advanced coding, mathematics, or multistep planning | Use the highest supported thinking level |

## Dated configuration examples

| Model | Default | Supported levels |
|---|---|---|
| Gemini 4 Argon (deprecated; dropped from the table on 2026-12-17) | `medium` | `low`, `medium`, `high` |
| Gemini 3.8 Flash | `medium` | `low`, `medium`, `high` |
| Gemini 3.5 Flash-Lite | `minimal` | `minimal`, `low`, `medium`, `high` |
| Gemini 3.1 Pro preview | `high` | `low`, `medium`, `high` |

## Limits

These values were checked on 2026-10-19. Maximum thinking means the selected model's supported maximum, not a universal `max` parameter. Thinking uses billable tokens; output limits include both thinking and response tokens. Dynamic thinking adjusts within a model; it does not itself select another provider or model.

## Related

- [[references/sources/google-gemini-models]]
- [[concepts/model-effort-selection]]
- [[concepts/facets/difficulty]]

## Historical guidance — checked 2026-12-17

The 2026-12-17 capture (`_raw/_archived/2026-12-17-google-gemini-thinking.md`) replaces Markdoc markup with plain Markdown and HTML tables and adds C# examples. Content changes: ^[extracted]

- The `gemini-4-argon` row is gone from the thinking-level table (Argon is deprecated; see [[references/sources/google-gemini-models]]), and the Gemini 4 output-limit list now names only `gemini-4-carbon`, `gemini-4-neon` and `gemini-4-hydrogen`. The 32,768-token non-streaming foreground cap now applies to `gemini-4-carbon` alone.
- New rows: `gemini-nano-banana-3` and `gemini-nano-banana-2.1`, both "On (medium)" with `minimal`, `medium`, `high`. The `medium` and `minimal` rows of the level guide now name both image models.

Defaults and levels of `gemini-4-carbon` (`medium`; `low`, `medium`, `high`), `gemini-4-neon` and `gemini-4-hydrogen` (`high`; `low`, `medium`, `high`, `xhigh`), `gemini-3.8-flash` and `gemini-3.5-flash-lite` are unchanged, as are the "start with `high`, reserve `xhigh`" guidance and the 65,536-token default synchronous cap. Gemini Titanium is not listed. ^[extracted]

## Current guidance — checked 2026-12-04

The 2026-12-04 capture (`_raw/_archived/2026-12-04-google-gemini-thinking.md`) differs from 2026-11-26 only by dropping the `gemini-2.5-pro` and `gemini-2.5-flash` rows from the model table. Defaults and levels for the Gemini 4 models, including `gemini-4-argon` (`medium` by default), are unchanged. ^[extracted]

## Current guidance — checked 2026-11-26

`gemini-4-neon` is now documented alongside `gemini-4-hydrogen` in the official thinking guide: both default to `high` and support `low`, `medium`, `high`, and `xhigh`. Both `gemini-4-neon` and `gemini-4-hydrogen` also support up to `65,536` tokens on non-streaming synchronous foreground calls (`background=False`), whereas `gemini-4-carbon` and `gemini-4-argon` default to `medium`, support `low`, `medium`, and `high`, and cap non-streaming foreground calls at `32,768` tokens. `minimal` remains unsupported on all Gemini 4 models. `gemini-4-helium` is not listed. ^[extracted]

## Current guidance — checked 2026-11-13

Carbon and Argon default to medium and support low, medium and high. Hydrogen defaults to high and supports low, medium, high and xhigh. For complex work, start at high. Reserve Hydrogen xhigh for hard multistep coding and agentic problems where high falls short and additional latency and tokens are acceptable. Do not map advanced work unconditionally to the maximum supported level. Evaluate all four Hydrogen levels with enough output budget and keep the lowest meeting the quality bar. Minimal is not supported by Gemini 4 or 3.8 Flash. Output budgets include thinking; an exhausted budget can produce truncated or empty output. Long decode beyond 65,536 requires background execution or continuation under the documented API conditions. Earlier supported-model rows remain valid dated records, not a complete current catalog.

Related: [[concepts/model-effort-selection]], [[synthesis/vendor-guided-model-selection]].

## Sources

- [[_raw/_archived/2026-10-19-google-gemini-thinking]] — bounded original excerpt and canonical origin; page update date differs from access date.

- [[_raw/_archived/2026-11-13-google-gemini-thinking]] — 2026-11-13 capture; extraction limitations are recorded in its frontmatter.
- [[_raw/_archived/2026-12-04-google-gemini-thinking]] — 2026-12-04 full Markdown capture; only the Gemini 2.5 rows were removed.
- [[_raw/_archived/2026-11-26-google-gemini-thinking]] — 2026-11-26 full Markdown capture adding `gemini-4-neon` defaults, `xhigh` guidance, and 65,536 non-streaming cap.
- [[_raw/_archived/2026-12-17-google-gemini-thinking]] — 2026-12-17 full Markdown capture: Argon row removed, Nano Banana rows added; Gemini 4 defaults unchanged.

- [[_raw/_archived/2026-12-23-google-gemini-thinking]] — complete current guide.
