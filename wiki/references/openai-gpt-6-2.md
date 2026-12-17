---
title: >-
  OpenAI GPT-6.2 Astra and GPT-6.2 Sol
category: entities
tags: [entity, openai, gpt-6.2, astra, sol, codex]
sources:
  - "url:https://openai.com/index/introducing-gpt-6-2-astra-sol"
  - "url:https://developers.openai.com/api/docs/guides/model-selection"
  - "url:https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra"
  - "url:https://developers.openai.com/codex/models"
created: 2026-11-18T08:00:21Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  OpenAI's November 2026 Astra (gpt-6.2-astra, superseded by GPT-6.3 Astra on 2026-12-11 and now an earlier Astra model in Codex) and cost-efficient Sol (gpt-6.2-sol, still the recommended API starting model) reasoning models.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.65
lifecycle: draft
lifecycle_changed: 2026-11-18
snapshots:
  - "[[_raw/_archived/2026-12-17-openai-model-selection|2026-12-17-openai-model-selection]]"
  - "[[_raw/_archived/2026-12-17-openai-codex-models|2026-12-17-openai-codex-models]]"
---

# OpenAI GPT-6.2 Astra and GPT-6.2 Sol

Released **2026-11-17**, **GPT-6.2 Astra** (`gpt-6.2-astra`) and **GPT-6.2 Sol** (`gpt-6.2-sol`) form OpenAI's primary frontier and everyday-efficiency tier across ChatGPT Work, Codex, and the OpenAI API. ^[extracted]

## Status — checked 2026-12-17

- **GPT-6.2 Astra is superseded by [[references/openai-gpt-6-3-astra|GPT-6.3 Astra]]** (released 2026-12-11). The model-selection guide no longer lists it; the Codex models page lists it under "Additional models" as "An earlier Astra model for complex coding and research tasks." (ChatGPT web, mobile and desktop; Codex app and CLI; default context in Codex 272,000 tokens). No retirement date has been announced. ^[extracted]
- The API migration path is to change the model from `gpt-6.2-astra` to `gpt-6.3-astra`; see [[references/sources/openai-gpt-6-3-prompting]]. ^[extracted]
- **GPT-6.2 Sol is current**: "For most API workflows, start with **GPT-6.2 Sol** at medium reasoning effort." It keeps its "Efficient everyday work" role and is the Codex replacement for GPT-5.5 and GPT-5.6 Sol. In Codex, `model_context_window` supports up to 872,000 tokens for GPT-6.2 Sol (default 500,000); the 2026-12-04 page had said up to 1 million. ^[extracted]
- The GPT-6.2 prompting guide moved from `/latest-model` to `/latest-model/gpt-6.2-astra`. ^[extracted]
- bench-router keeps the GPT-6.2 Astra Low/Medium/Extra high starting rows (quoted from the 2026-11-26 capture) and its Max/Ultra escalation entries, because the model stays selectable in Codex. ^[extracted]

## Model Profiles

| Model ID | Role | API Pricing (Input / Cached / Output per 1M) | Supported Effort (`medium` default) |
|---|---|---|---|
| `gpt-6.2-astra` | Complex professional work, scientific analysis, 3D/design, open-ended research (2026-11-18 role; earlier Astra model since 2026-12-11) | $8.00 / $0.40 / $40.00 | `low`, `medium`, `high`, `xhigh`, `max`, `ultra` (`none`/`minimal` rejected) |
| `gpt-6.2-sol` | Efficient everyday coding, document drafting, multistep app workflows | $2.00 / $0.10 / $10.00 | `low`, `medium`, `high`, `xhigh`, `max`, `ultra` (`none`/`minimal` rejected) |

## Benchmark Snapshot (2026-11-18)

- **AA Intelligence Index v5**: Astra **62** (#2 overall), Sol **57**. ^[extracted]
- **Agents' Last Exam**: Astra **78.3%** (+5.2 pts vs GPT-6 Astra, +5.5 pts vs Claude Fable 5.2). ^[extracted]
- **Terminal-Bench-Science 0.1**: Astra **+9 pp** vs GPT-6 Astra. ^[extracted]
- **Terminal-Bench 4.1 (Codex)**: Sol (max) **61.5% (±2.8%)**. ^[extracted]
- **FrontierCode 2.0**: Sol (max) **43.8%**, within 0.5 pts of Astra at ~1/5 cost. ^[extracted]

By 2026-12-11 GPT-6.3 Astra scored 64 on the AA Intelligence Index (GPT-6.2 Astra 62) and 71.74% on the Vals Index (GPT-6.2 Astra 66.91%). ^[extracted]

## Related

- [[references/openai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-3-release]]
- [[references/sources/openai-gpt-6-2-release]]
- [[references/sources/openai-gpt-6-2-prompting]]
- [[references/sources/openai-model-selection]]
- [[concepts/responses-api-prefix-continuity]]
- [[synthesis/Research: OpenAI GPT-6.2 Astra and GPT-6.2 Sol]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]

## Sources

- [[_raw/_archived/2026-12-17-openai-model-selection]] — GPT-6.2 Astra absent, GPT-6.2 Sol medium start.
- [[_raw/_archived/2026-12-17-openai-codex-models]] — GPT-6.2 Astra under "Additional models".
- [[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra]] — GPT-6.3 vs GPT-6.2 Astra Intelligence Index.
- [[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra]] — GPT-6.2 Astra Vals Index 66.91% as cited in the GPT-6.3 update.
