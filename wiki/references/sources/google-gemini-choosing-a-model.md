---
title: >-
  Google AI Studio: Choosing a Gemini model
category: references
tags: [source, google, gemini-4, model-selection, effort]
sources:
  - "url:https://aistudio.google.com/docs/choosing-a-model.md"
  - "url:https://aistudio.google.com/docs/models/gemini-4-neon.md"
source_url: "https://aistudio.google.com/docs/choosing-a-model.md"
created: 2026-11-19T08:02:38Z
updated: 2026-12-23T05:13:47Z
as_of: 2026-12-23
summary: >-
  Current Google selection guidance positions Helium alongside Neon and Carbon; previous Hydrogen advice is dated.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.67
lifecycle: draft
lifecycle_changed: 2026-11-19
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-11-19-google-gemini-choosing-a-model|2026-11-19-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-11-19-google-gemini-4-neon-model-page|2026-11-19-google-gemini-4-neon-model-page]]"
  - "[[_raw/_archived/2026-11-26-google-gemini-choosing-a-model|2026-11-26-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-12-04-google-gemini-choosing-a-model|2026-12-04-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-choosing-a-model|2026-12-17-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-12-23-google-gemini-choosing-a-model|2026-12-23-google-gemini-choosing-a-model]]"
---

# Google AI Studio: Choosing a Gemini model

Google's official selection guide (`aistudio.google.com/docs/choosing-a-model.md`, first checked 2026-11-19, historical comparison checked 2026-12-17) recommends matching reasoning depth, response speed, and token price across four general-purpose models. ^[extracted]


## Current guidance — checked 2026-12-23

Helium is the fast option for high-volume work and parallel subagents, with `minimal`, `low`, `medium`, `high` (default), and `xhigh` thinking. Neon targets interactive engineering; Carbon targets deeper long-horizon work. Google lists Hydrogen → Helium as a recommended upgrade, not a retirement notice. ^[extracted]

## Historical model comparison — 2026-12-17

The Speed, Thinking levels and Price columns are verbatim from the 2026-12-17 capture. The Role column summarizes that capture's "When to choose each model" bullets; the access notes come from the paragraph under the table. ^[inferred]

| Model | Speed | Thinking levels | Price per 1M tokens (input / output) | Role (summary) |
|---|---|---|---|---|
| `gemini-4-carbon` | Deliberate | `low`, `medium` (default), `high` | $4.00 / $20.00 (the 2026-11-26 page showed $2.00 / $10.00 as promotional pricing through Nov 30, 2026) | Long-horizon asynchronous work and deep verification: multi-hour background runs, deep research, formal proofs, security audits; escalation when Neon at `high` or `xhigh` gets stuck; paid API tier only |
| `gemini-4-neon` | Moderate | `low`, `medium`, `high` (default), `xhigh` | $3.00 / $15.00 | Complex, interactive software engineering, dense knowledge work, science: multi-file refactoring, repository-wide debugging, analysis while a developer or agent waits; paid API tier only |
| `gemini-4-hydrogen` | Fast | `low`, `medium`, `high` (default), `xhigh` | $1.50 / $7.50 | Everyday coding and agentic workflows: interactive web apps, routine code edits, multimodal document pipelines, parallel worker subagents; free & paid tiers |
| `gemini-3.5-flash-lite` | Fastest | `minimal` (default), `low`, `medium`, `high` | $0.30 / $2.50 | High-volume translation, summarization, structured JSON extraction, sub-second latency targets; free & paid tiers |

## Historical selection guidance — 2026-12-17

- **Default to `gemini-4-hydrogen`**: Cuts fabricated claims by >5x vs Gemini 3.8 Flash by flagging missing context instead of guessing, and batches read/search tool calls in parallel. ^[extracted]
- **Escalate to `gemini-4-neon`**: Sits between Hydrogen and Carbon. Finishes faster with fewer output tokens than Carbon while handling harder reasoning than Hydrogen. Choose when Hydrogen is not enough and Carbon's extra verification is not required. ^[extracted]
- **Escalate to `gemini-4-carbon`**: Spends more thinking tokens per turn to test hypotheses, isolate root causes across repositories, and check fixes against tests. ^[extracted]
- **Pair models via Interactions API**: Because Carbon, Neon, and Hydrogen share the same request schema, 1M unified context window, and tools, workflows can pass `previous_interaction_id` from a planner (`gemini-4-carbon` or `gemini-4-neon`) to an executor (`gemini-4-hydrogen`). ^[extracted]
- **Upgrade paths** (verbatim table, 2026-11-26 capture): `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3-flash-preview` → `gemini-4-hydrogen`; `gemini-3.1-pro-preview` → `gemini-4-neon` (or `gemini-4-carbon` for your hardest problems). ^[extracted]
- **Wording note**: the page's "When to choose each model" bullets carry no literal "default" for Hydrogen; the "Default/Escalate" labels above are this wiki's summary. `bench_router/guidelines.toml` quotes those bullets verbatim as the Gemini 4 and Flash-Lite roles. ^[inferred]
- **Specialized models** (2026-12-17 capture): `gemini-decision-2` for zero-output-token classification, routing and scoring, `gemini-nano-banana-3` for images, `gemini-omni-1.2-flash` for video, `gemini-live-1` for production real-time voice and video agents, `gemini-live-duplex-1` for full-duplex audiovisual peers, and `gemini-transcribe-1` / `gemini-transcribe-live-1` for speech-to-text. ^[extracted]

## Limits

Vendor selection guidance reflects Google's recommended defaults and pricing tiers as of the capture date. Google AI Studio plan access: Hydrogen and Flash-Lite are free on all plans; Neon is on paid AI Pro or Ultra (the word "paid" was added on 2026-12-17); Carbon is on AI Ultra; Carbon and Neon require the paid API tier. It does not establish cross-provider rankings or local CLI quota availability.

## Update — checked 2026-12-17

The 2026-12-17 capture (`_raw/_archived/2026-12-17-google-gemini-choosing-a-model.md`) replaces Markdoc `{% tabs %}` and `{% id %}` markup with plain Markdown and `{#id}` anchors. The model table, thinking levels, prices and the "When to choose each model" bullets for Carbon, Neon and Hydrogen are unchanged. ^[extracted]

Content changes: ^[extracted]

- `gemini-decision-1` → `gemini-decision-2` in the intro, the Flash-Lite bullet and the specialized-models table.
- Specialized-models table: images move to `gemini-nano-banana-3`; real-time voice and video to `gemini-live-1` ("production"); new rows for `gemini-live-duplex-1` and for `gemini-transcribe-1` / `gemini-transcribe-live-1`; music to `lyria-4` (or `lyria-3.5` for image-to-music).
- Upgrade table: new rows `gemini-3.5-transcribe`, `gemini-3.5-transcribe-live` → `gemini-transcribe-1` or `gemini-transcribe-live-1`; `gemini-decision-1` → `gemini-decision-2`; `gemini-3.8-live`, `gemini-3.8-live-extended-thinking`, `gemini-4-live` → `gemini-live-1`.
- Access note: "you can also access Neon on paid AI Pro or Ultra".

Gemini Titanium is not on this page. ^[extracted] See [[synthesis/Research: Google Gemini Titanium]].

## Update — checked 2026-12-04

The 2026-12-04 capture (`_raw/_archived/2026-12-04-google-gemini-choosing-a-model.md`) lists Carbon at $4.00 / $20.00 and drops the promotional-pricing note. Its upgrade table now sends `gemini-4-argon` to `gemini-4-carbon` (or `gemini-4-neon` for faster responses), and real-time voice moves to `gemini-4-live` and `gemini-4-live-translate`. Model roles and thinking levels are unchanged. ^[extracted]

## Related

- [[references/google-gemini-4-neon]]
- [[references/sources/google-gemini-4-neon-release]]
- [[references/sources/google-gemini-models]]
- [[concepts/model-effort-selection]]
- [[synthesis/vendor-guided-model-selection]]
- [[synthesis/Research: Google Gemini 4 Neon]]

## Sources

- [[_raw/_archived/2026-11-19-google-gemini-choosing-a-model]]
- [[_raw/_archived/2026-11-26-google-gemini-choosing-a-model]]
- [[_raw/_archived/2026-12-04-google-gemini-choosing-a-model]] — 2026-12-04 full Markdown capture: Carbon price $4.00 / $20.00, Argon migration row.
- [[_raw/_archived/2026-12-17-google-gemini-choosing-a-model]] — 2026-12-17 full Markdown capture: plain-Markdown format, Decision 2, Gemini Live 1 and Transcribe 1 rows; roles unchanged.

- [[_raw/_archived/2026-12-23-google-gemini-choosing-a-model]] — complete current guide.
