---
title: >-
  OpenAI GPT-6.3 Astra
category: entities
tags: [entity, openai, gpt-6.3, astra, codex]
sources:
  - "url:https://developers.openai.com/codex/whats-new/gpt-63-astra"
  - "url:https://developers.openai.com/api/docs/guides/model-selection"
  - "url:https://developers.openai.com/api/docs/guides/latest-model"
  - "url:https://developers.openai.com/codex/models"
created: 2026-12-17T06:30:00Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  OpenAI's December 2026 flagship (gpt-6.3-astra) for coding, design, and research; replaces GPT-6.2 Astra as the Astra model in model selection and Codex, and adds persistent reasoning plus audio and video understanding.
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
snapshots:
  - "[[_raw/_archived/2026-12-17-openai-model-selection|2026-12-17-openai-model-selection]]"
  - "[[_raw/_archived/2026-12-17-openai-codex-models|2026-12-17-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3|2026-12-17-openai-latest-model-gpt-6-3]]"
  - "[[_raw/_archived/2026-12-17-openai-whats-new-gpt-6-3-astra|2026-12-17-openai-whats-new-gpt-6-3-astra]]"
  - "[[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra|2026-12-17-artificial-analysis-gpt-6-3-astra]]"
  - "[[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra|2026-12-17-vals-ai-gpt-6-3-astra]]"
---

# OpenAI GPT-6.3 Astra

Released **2026-12-11** in ChatGPT, Codex, and the API, **GPT-6.3 Astra** (`gpt-6.3-astra`) is OpenAI's flagship model "for coding, visual design, and professional work". It replaces [[references/openai-gpt-6-2|GPT-6.2 Astra]] as the Astra model in the model-selection guide and in Codex, where GPT-6.2 Astra is now "An earlier Astra model for complex coding and research tasks." ^[extracted]

## Model profile

| Field | Value | Source |
|---|---|---|
| Model ID | `gpt-6.3-astra` | Codex models, Using GPT-6.3 |
| Role ("Meet the models") | "Coding, design, and research. Extend an existing app, turn a sketch into a 3D model, or test a study’s assumptions with code." | Model selection |
| API price | $8 / $40 per 1M input/output below 272K input tokens; $16 / $60 above, applied to the full request | Artificial Analysis (not an OpenAI page) |
| Context | 1M context, 128k max output (Vals); Codex default 272,000 tokens, `model_context_window` up to 872,000 | Vals AI, Codex models |
| Not supported | Pro mode, Ultrafast mode | Using GPT-6.3 |
| New | Persistent reasoning (beta, up to 24 hours), audio understanding, video understanding | Using GPT-6.3 |

The captured OpenAI pages do not list the supported `reasoning.effort` values for GPT-6.3 Astra. They mention `low` (Codex "Light" first pass), `medium`, `high`, `xhigh`, and `max` (the model-selection tables and the persistent-reasoning text); Artificial Analysis also evaluated `max` and `xhigh`. The local Codex model cache (`~/.codex/models_cache.json`, checked 2026-12-17; not a published page) lists `low`, `medium`, `high`, `xhigh`, `max`, `ultra` and `persistent`, default `low`, context window 272,000 (max 872,000). ^[inferred]

## Official starting points (model-selection guide, 2026-12-17)

| Effort | Workload, verbatim |
|---|---|
| Low | Turning a clear brief into polished work that follows your existing style and conventions. |
| Medium | Revising an app to match a mockup while keeping its existing features working. |
| Extra high | Comparing conflicting studies and testing which assumptions could change your decision. |

- API strategy: "Choose **GPT-6.3 Astra** to trace a bug across services, build an interface from a mockup, or test a research hypothesis with code." ^[extracted]
- Persistent reasoning: "For tasks that need many rounds of testing, use persistent reasoning in the Responses API instead of setting a fixed reasoning effort. This gives GPT-6.3 Astra up to 24 hours to work." ^[extracted]
- Codex: "For GPT-6.3 Astra, try **Light** (`low` in configuration) for a quick first pass." ^[extracted]
- It is listed first ("strongest fit") in all six "Model strengths" work types; three of them (3D and design, Creating deliverables, Computer use) carry an "(estimate)" label. ^[extracted]

## Benchmark snapshot (checked 2026-12-17)

- **AA Intelligence Index v5**: **64** at `max` (#2; Claude Fable 5.2 65, Gemini 4 Neon 62), $6.13 per task; **63** in persistent reasoning at ~3x the cost of `max`. ^[extracted]
- **AA Coding Agent Index**: Codex with GPT-6.3 Astra (`max`) **55**, 5th place. ^[extracted]
- **AA-Omniscience hallucination rate**: **64%**, up 5 points from GPT-6.2 Astra. ^[extracted]
- **Vals Index v2.3**: **71.74% ± 1.13**, #1 of 35 (GPT-6.2 Astra: 66.91%), $19.70 per test, evaluated at `max`. ^[extracted]
- **Terminal-Bench 4.1 (Vals)**: **71.72% ± 5.30**, #1 of 44; **Terminal-Bench-Science**: 81.43% (Vals) and 83% (AA), #1 on both. ^[extracted]
- **SWE-bench Multimodal (Vals)**: 43.13%, #14 of 25. ^[extracted]

Details: [[references/sources/artificial-analysis-gpt-6-3-astra]], [[references/sources/vals-ai-gpt-6-3-astra]].

## bench-router

`bench_router/guidelines.toml` (revision `2026-12-17.1`) adds the three starting rows above, the table rows `high` ("Create slides or spreadsheets"; Creating deliverables, Higher quality outputs) and `max` ("Animate a 3D model"; 3D and design, Higher quality outputs), the "Meet the models" role, Max/Ultra escalation entries, and the `openai_prompting_gpt_6_3` prompt source for this model. The bundled default profile `codex-astra-medium` now runs `codex -m gpt-6.3-astra` at `medium` with `context_tokens = 272000`. Codex lists `persistent` as a reasoning level, but the guide places no effort by that name, so a discovered `persistent` profile stays unguided. ^[extracted]

## Related

- [[references/sources/openai-gpt-6-3-release]]
- [[references/sources/openai-gpt-6-3-prompting]]
- [[references/sources/openai-model-selection]]
- [[references/sources/artificial-analysis-gpt-6-3-astra]]
- [[references/sources/vals-ai-gpt-6-3-astra]]
- [[references/openai-gpt-6-2]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]

## Sources

- [[_raw/_archived/2026-12-17-openai-model-selection]]
- [[_raw/_archived/2026-12-17-openai-codex-models]]
- [[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3]]
- [[_raw/_archived/2026-12-17-openai-whats-new-gpt-6-3-astra]]
- [[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra]]
- [[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra]]
