---
title: >-
  OpenAI: GPT-6.3 Astra launch (ChatGPT, Codex, API)
category: references
tags: [source, openai, astra, benchmarks]
sources:
  - "url:https://developers.openai.com/codex/whats-new/gpt-63-astra"
  - "url:https://developers.openai.com/codex/models"
  - "url:https://developers.openai.com/api/docs/guides/latest-model"
  - "url:https://x.com/OpenAI/status/2131479599213351401"
  - "url:https://www.macrumors.com/2026/12/11/openai-gpt-6-3-astra/"
source_url: "https://developers.openai.com/codex/whats-new/gpt-63-astra"
created: 2026-12-17T06:30:00Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  Launch facts for GPT-6.3 Astra (released 2026-12-11): rollout channels, persistent mode, audio and video understanding, Codex context and effort notes, pricing, and the reported Preparedness ratings.
provenance:
  extracted: 0.85
  inferred: 0.15
  ambiguous: 0.0
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-17
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-17-openai-whats-new-gpt-6-3-astra|2026-12-17-openai-whats-new-gpt-6-3-astra]]"
  - "[[_raw/_archived/2026-12-17-openai-codex-models|2026-12-17-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3|2026-12-17-openai-latest-model-gpt-6-3]]"
  - "[[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra|2026-12-17-artificial-analysis-gpt-6-3-astra]]"
---

# OpenAI: GPT-6.3 Astra launch (ChatGPT, Codex, API)

OpenAI released **GPT-6.3 Astra** (`gpt-6.3-astra`) on **2026-12-11**. The Codex "What's new" note calls it "our most capable model yet for coding, visual design, and analysis" and says "It’s rolling out today in ChatGPT, Codex, and the API." No new Sol, Terra, or Luna model shipped with it. ^[extracted]

## Access

- **ChatGPT desktop app**: choose GPT-6.3 Astra below the message box; open **Advanced** if the Power slider is shown. ^[extracted]
- **Codex**: the app's model picker, or `/model` in the CLI; "If GPT-6.3 Astra appears in the list, you can start a session with `codex -m gpt-6.3-astra`." ^[extracted]
- **Responses API**: model `gpt-6.3-astra`. ^[extracted]
- **ChatGPT plans** (Codex models page): "The example shows a Pro account with **Light**, **Medium**, and **Pro** for GPT-6.3 Astra. On Plus, the Astra options are **Light** and **Medium**." ^[extracted]

## New capabilities

- **Persistent mode / persistent reasoning**: "GPT-6.3 Astra can work on a single request for hours, checking its progress and trying different approaches without waiting for another prompt." In Codex it is the infinity button (∞) next to the reasoning slider, and "Persistent mode can use substantially more tokens." In the Responses API, persistent reasoning "is available in beta and gives Astra up to 24 hours to work on a request." ^[extracted]
- **Audio and video understanding**: Astra "can analyze speech, music, and background sounds directly from a recording" and, in video, "follows movement across frames and matches what it hears to what happens on screen." ^[extracted]
- **Where it shines** (vendor headings): web design, software engineering, video and animation, 3D design and engineering, financial analysis, research and reporting. Software engineering: "Astra follows the patterns your team uses to write and test code. It’s better at working through problems on its own and recognizing when it needs your input." ^[extracted]

## Codex settings

- **Default context in Codex**: 272,000 tokens. "To increase the context window for GPT-6.3 Astra or GPT-6.2 Sol in Codex, set `model_context_window` in `config.toml`. The setting supports up to 872,000 tokens for either model." (The 2026-12-04 page said GPT-6.2 Astra and Sol each supported up to 1 million tokens.) ^[extracted]
- **Starting effort**: "For GPT-6.3 Astra, try **Light** (`low` in configuration) for a quick first pass. To generate tokens faster at the same effort, switch from Standard to Fast mode." ^[extracted]
- **Ultra and Persistent**: "In Codex, **Ultra** mode uses subagents to work on different parts of a task in parallel. With GPT-6.3 Astra, use Persistent mode when you want Codex to work through several stages of a task on its own." ^[extracted]
- **GPT-6.2 Astra** moved to "Additional models": "An earlier Astra model for complex coding and research tasks." ^[extracted]

## API migration

Change the model ID from `gpt-6.2-astra` to `gpt-6.3-astra`; most settings, tools, and reasoning effort can stay. GPT-6.3 Astra does not support **Pro mode** or **Ultrafast mode**. Details: [[references/sources/openai-gpt-6-3-prompting]]. ^[extracted]

## Pricing

Artificial Analysis reports: "Below 272K input tokens, GPT-6.3 Astra is priced at $8/$40, same as GPT-6.2 Astra. GPT-6.3 Astra uses tiered pricing, with requests above 272K input tokens priced at $16/$60 (2× input, 1.5× output), applied to the full request." Vals AI lists token costs of $8.00/$40.00. No OpenAI pricing page was captured, and no cached-input price was captured for GPT-6.3 Astra. ^[extracted]

## Benchmarks reported by independent evaluators

- **Artificial Analysis Intelligence Index v5**: 64 at `max` (#2, behind Claude Fable 5.2 at 65, ahead of Gemini 4 Neon at 62); 63 in persistent reasoning. See [[references/sources/artificial-analysis-gpt-6-3-astra]]. ^[extracted]
- **Vals Index**: 71.74% ± 1.13, #1 of 35; Terminal-Bench 4.1 71.72%, #1 of 44. See [[references/sources/vals-ai-gpt-6-3-astra]]. ^[extracted]

No OpenAI launch post with first-party benchmark tables was captured. ^[extracted]

## Safety (secondary report)

MacRumors (2026-12-11) reports that GPT-6.3 Astra is "rated Critical for cybersecurity and High for AI self-improvement, biological, and chemical" under OpenAI's Preparedness Framework. No system card was captured; treat this as unverified. ^[inferred]

## Related

- [[references/openai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-3-prompting]]
- [[references/sources/openai-model-selection]]
- [[references/sources/artificial-analysis-gpt-6-3-astra]]
- [[references/sources/vals-ai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-2-release]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]

## Sources

- [[_raw/_archived/2026-12-17-openai-whats-new-gpt-6-3-astra]] — Codex "What's new" launch note, dated December 11, 2026.
- [[_raw/_archived/2026-12-17-openai-codex-models]] — Codex models page (access, context window, starting effort, additional models).
- [[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3]] — "Using GPT-6.3" guide (what's new, migration).
- [[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra]] — pricing tiers and Intelligence Index.
- Secondary, not captured: OpenAI announcement on X (`https://x.com/OpenAI/status/2131479599213351401`); MacRumors, "OpenAI GPT-6.3 Astra" (`https://www.macrumors.com/2026/12/11/openai-gpt-6-3-astra/`).
