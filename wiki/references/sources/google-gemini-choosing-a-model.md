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
updated: 2026-12-04T00:30:00Z
as_of: 2026-12-04
summary: >-
  Official Google AI Studio model selection guide comparing Gemini 4 Carbon, Neon, Hydrogen, and 3.5 Flash-Lite, thinking levels, and multi-step model pairing.
provenance:
  extracted: 1.0
  inferred: 0.0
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
---

# Google AI Studio: Choosing a Gemini model

Google's official selection guide (`aistudio.google.com/docs/choosing-a-model.md`, checked 2026-11-19) recommends matching reasoning depth, response speed, and token price across four general-purpose models. ^[extracted]

## Model Comparison Table

| Model | Speed | Thinking levels | Price per 1M tokens (input / output) | Tier & Role |
|---|---|---|---|---|
| `gemini-4-carbon` | Deliberate | `low`, `medium` (default), `high` | $4.00 / $20.00 (the 2026-11-26 page showed $2.00 / $10.00 as promotional pricing through Nov 30, 2026) | Hardest architecture, multi-file debugging, science, security audits; paid tier only |
| `gemini-4-neon` | Moderate | `low`, `medium`, `high` (default), `xhigh` | $3.00 / $15.00 | Complex high-frequency engineering, knowledge work, science; paid tier only |
| `gemini-4-hydrogen` | Fast | `low`, `medium`, `high` (default), `xhigh` | $1.50 / $7.50 | Default for everyday coding, interactive apps, parallel workers; free & paid tiers |
| `gemini-3.5-flash-lite` | Fastest | `minimal` (default), `low`, `medium`, `high` | $0.30 / $2.50 | High-volume extraction, translation, summarization, sub-second targets; free & paid tiers |

## Selection Guidance

- **Default to `gemini-4-hydrogen`**: Cuts fabricated claims by >5x vs Gemini 3.8 Flash by flagging missing context instead of guessing, and batches read/search tool calls in parallel. ^[extracted]
- **Escalate to `gemini-4-neon`**: Sits between Hydrogen and Carbon. Finishes faster with fewer output tokens than Carbon while handling harder reasoning than Hydrogen. Choose when Hydrogen is not enough and Carbon's extra verification is not required. ^[extracted]
- **Escalate to `gemini-4-carbon`**: Spends more thinking tokens per turn to test hypotheses, isolate root causes across repositories, and check fixes against tests. ^[extracted]
- **Pair models via Interactions API**: Because Carbon, Neon, and Hydrogen share the same request schema, 1M unified context window, and tools, workflows can pass `previous_interaction_id` from a planner (`gemini-4-carbon` or `gemini-4-neon`) to an executor (`gemini-4-hydrogen`). ^[extracted]
- **Upgrade paths** (verbatim table, 2026-11-26 capture): `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3-flash-preview` → `gemini-4-hydrogen`; `gemini-3.1-pro-preview` → `gemini-4-neon` (or `gemini-4-carbon` for your hardest problems). ^[extracted]
- **Wording note**: the page's "When to choose each model" bullets carry no literal "default" for Hydrogen; the "Default/Escalate" labels above are this wiki's summary. `bench_router/guidelines.toml` quotes those bullets verbatim as the Gemini 4 and Flash-Lite roles. ^[inferred]
- **Specialized models**: `gemini-decision-1` for zero-output-token classification/routing/scoring, Nano Banana for images, Gemini Omni for video, and Gemini 3.8 Live for real-time voice. ^[extracted]

## Limits

Vendor selection guidance reflects Google's recommended defaults and pricing tiers as of 2026-11-26 (updated from 2026-11-19: Carbon's $2/$10 rate through 2026-11-30 is labeled promotional pricing, and Google AI Studio plan access is clarified — Hydrogen and Flash-Lite are free on all plans, Neon on AI Pro/Ultra, Carbon on AI Ultra, while Carbon and Neon require the paid API tier). It does not establish cross-provider rankings or local CLI quota availability.

## Update — checked 2026-12-04

The 2026-12-04 capture (`_raw/_archived/2026-12-04-google-gemini-choosing-a-model.md`) lists Carbon at $4.00 / $20.00 and drops the promotional-pricing note. Its upgrade table now sends `gemini-4-argon` to `gemini-4-carbon` (or `gemini-4-neon` for faster responses), and real-time voice moves to `gemini-4-live` and `gemini-4-live-translate`. Model roles and thinking levels are unchanged. ^[extracted]

## Sources

- [[_raw/_archived/2026-11-19-google-gemini-choosing-a-model]]
- [[_raw/_archived/2026-11-26-google-gemini-choosing-a-model]]
- [[_raw/_archived/2026-12-04-google-gemini-choosing-a-model]] — 2026-12-04 full Markdown capture: Carbon price $4.00 / $20.00, Argon migration row.

## Related

- [[references/google-gemini-4-neon]]
- [[references/sources/google-gemini-4-neon-release]]
- [[references/sources/google-gemini-models]]
- [[concepts/model-effort-selection]]
- [[synthesis/vendor-guided-model-selection]]
- [[synthesis/Research: Google Gemini 4 Neon]]
