---
title: >-
  Research: OpenAI GPT-6.3 Astra
category: synthesis
tags: [openai, gpt-6.3, astra, benchmarks, research]
sources:
  - "url:https://developers.openai.com/codex/whats-new/gpt-63-astra"
  - "url:https://developers.openai.com/api/docs/guides/model-selection"
  - "url:https://developers.openai.com/api/docs/guides/latest-model"
  - "url:https://developers.openai.com/codex/models"
  - "url:https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence"
  - "url:https://www.vals.ai/models/openai_gpt-6.3-astra"
created: 2026-12-17T06:30:00Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  What changed with the GPT-6.3 Astra release (2026-12-11) in OpenAI's guides, independent benchmarks, and bench-router's guidelines and default profile, with the open persistent-reasoning matching item.
provenance:
  extracted: 0.8
  inferred: 0.2
  ambiguous: 0.0
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
snapshots:
  - "[[_raw/_archived/2026-12-17-openai-model-selection|2026-12-17-openai-model-selection]]"
  - "[[_raw/_archived/2026-12-17-openai-codex-models|2026-12-17-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3|2026-12-17-openai-latest-model-gpt-6-3]]"
  - "[[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-2|2026-12-17-openai-latest-model-gpt-6-2]]"
  - "[[_raw/_archived/2026-12-17-openai-whats-new-gpt-6-3-astra|2026-12-17-openai-whats-new-gpt-6-3-astra]]"
  - "[[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra|2026-12-17-artificial-analysis-gpt-6-3-astra]]"
  - "[[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra|2026-12-17-vals-ai-gpt-6-3-astra]]"
---

# Research: OpenAI GPT-6.3 Astra

## Overview

OpenAI released **GPT-6.3 Astra** (`gpt-6.3-astra`) on **2026-12-11** in ChatGPT, Codex, and the API. It replaces GPT-6.2 Astra as the Astra model; Sol, Terra and Luna did not change. API pricing stays at $8/$40 per 1M tokens below 272K input tokens (per Artificial Analysis). New: persistent reasoning (up to 24 hours, beta in the API), native audio and video understanding. It drops Pro mode and Ultrafast mode. ^[extracted]

## Key findings

- **Model selection**: a new "Meet the models" list; GPT-6.3 Astra takes the three Astra starting rows with new texts and the first place in all six "Model strengths" work types. "For most API workflows, start with **GPT-6.2 Sol** at medium reasoning effort" is unchanged. The page now prints per-task tables; "Fix a well-scoped bug" recommends GPT-6.1 Terra · Low (Balanced) and GPT-6.2 Sol · Low (Higher quality), where the 2026-10-26 interactive capture had GPT-6 Luna · Medium / High. [[references/sources/openai-model-selection]] ^[extracted]
- **Codex**: GPT-6.3 Astra is the recommended model "for demanding work across code, apps, or research"; GPT-6.2 Astra moved to "Additional models" ("An earlier Astra model for complex coding and research tasks."). Start GPT-6.3 Astra at **Light** (`low`) for a quick first pass. `model_context_window` now goes up to 872,000 tokens for GPT-6.3 Astra or GPT-6.2 Sol (was "up to 1 million" for the GPT-6.2 models on 2026-12-04); default context 272,000 for GPT-6.3 Astra. Persistent mode is the ∞ button next to the reasoning slider. [[references/sources/openai-gpt-6-3-release]] ^[extracted]
- **Prompting**: the "Using GPT-6.3" guide replaces the GPT-6.2 prompt blocks with "remove broad instructions one at a time" and five Codex system-prompt excerpts (independent judgment, task completion, progress updates, writing for others, code-driven animation). The GPT-6.2 guide moved to `/latest-model/gpt-6.2-astra` and is otherwise unchanged apart from a Background mode note. [[references/sources/openai-gpt-6-3-prompting]], [[references/sources/openai-gpt-6-2-prompting]] ^[extracted]
- **Independent benchmarks**:
  - **Artificial Analysis**: Intelligence Index **64** at `max` (#2; Claude Fable 5.2 65, Gemini 4 Neon 62) at **$6.13/task** (Fable 5.2 $26.54); Coding Agent Index **55** for Codex (5th); Terminal-Bench-Science **83%** (#1); hallucination rate **64%** (+5); persistent reasoning **63** at 3x the cost of `max`. [[references/sources/artificial-analysis-gpt-6-3-astra]] ^[extracted]
  - **Vals AI** (`max`): Vals Index **71.74%** (#1/35, GPT-6.2 Astra 66.91%), Vals Science Index **73.83%** (#1), Terminal-Bench 4.1 **71.72%** (#1/44), Vibe Code Bench v1.1.1 **85.22%** (#1), Code Migration v1.1 **91.83%** (#1); weak on SWE-bench Multimodal (43.13%, #14/25) and Tax Agent Bench (31.03%, #40/99). Cost $19.70/test vs AA's $6.13/task; the two use different task sets. [[references/sources/vals-ai-gpt-6-3-astra]] ^[extracted]
- **Safety**: MacRumors reports "Critical" for cybersecurity and "High" for AI self-improvement, biological and chemical under the Preparedness Framework; no system card was captured. [[references/sources/openai-gpt-6-3-release]] ^[inferred]

## What bench-router changed (2026-12-17)

- `guidelines.toml` (version and OpenAI revision `2026-12-17.1`): model-selection and Codex captures moved to 2026-12-17; new `openai_prompting_gpt_6_3` source (URL `/latest-model`, wiki [[references/sources/openai-gpt-6-3-prompting]]); `openai_prompting_gpt_6_2` now points at `/latest-model/gpt-6.2-astra` and the 2026-12-17 capture. ^[extracted]
- OpenAI `strategy` quotes the new Astra bullet. Start rows: `gpt-6.3-astra` low/medium/xhigh added; `gpt-6.2-astra` rows kept (quoted from the 2026-11-26 capture) because the model stays selectable in Codex; Luna low/xhigh texts updated to the current page (they had been stale since 2026-11-18). ^[extracted]
- Table cells as context rows: `gpt-6.1-terra:low` and `gpt-6.2-sol:low` ("Fix a well-scoped bug"; Software engineering, Balanced / Higher quality outputs) and `gpt-6-luna:medium` / `high` ("Make small edits to existing files"; Creating deliverables, Balanced / Higher quality outputs). Luna medium/high were the "Fix a well-scoped bug" picks before; the vendor changed that. Pairs the table names but the numbered list does not take their first table cell: `gpt-6.1-terra:high`, `gpt-6.2-sol:high`, `gpt-6.3-astra:high` and `gpt-6.3-astra:max` ("Animate a 3D model"). ^[extracted]
- Model roles for `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra` and `gpt-6-luna` from "Meet the models"; Max and Ultra escalation now include `gpt-6.3-astra`. ^[extracted]
- Bundled default profile `codex-astra-medium` now runs `codex -m gpt-6.3-astra` at `medium` (`config_revision = "2026-12-17"`); its `context_tokens` and `codex-luna-medium`'s are 272,000, the Codex default window. Earlier defaults had 1,000,000. Tests in `test_p0.py` and `test_evidence_policy.py` were updated for the new roles, the Terra `low` effort and the "Fix a well-scoped bug" context rows. ^[extracted]

## Contradictions & open questions

- **`gpt-6-3-astra-persistent` stays unmatched.** Artificial Analysis publishes a persistent-reasoning row next to the effort rows. Persistent reasoning is a mode that replaces the effort level (AA: "Persistent reasoning replaces effort levels"), not a `reasoning.effort` value, so no profile can carry it and the row stays unmatched. In the local snapshot written 2026-12-17 15:31, all six AA rows for GPT-6.3 Astra (`gpt-6-3-astra`, `-low`, `-medium`, `-high`, `-xhigh`, `-persistent`) were listed under `unmatched.aa`; whether the effort rows match after the GPT-6.3 profiles are added was not checked here. ^[inferred]
- **Supported effort values**: no captured OpenAI page lists the `reasoning.effort` values for GPT-6.3 Astra or says whether `ultra` is available; the escalation entry for Ultra follows the Codex page's general Max/Ultra rule. ^[inferred]
- **FrontierCode-AA 2.0**: AA's headline gives 48% "1 point behind Claude Fable 5.2", while its persistent-reasoning paragraph gives Codex with GPT-6.3 Astra 45 at `max` and 48 in persistent mode. The configuration behind the headline is unclear.
- **Context window**: Vals lists 1M context; the Codex page caps `model_context_window` at 872,000 tokens for GPT-6.3 Astra. The API limit was not captured from an OpenAI page.
- **Cached-input price and Preparedness ratings**: not on any captured OpenAI page.

## Sources

- [[references/openai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-3-release]]
- [[references/sources/openai-gpt-6-3-prompting]]
- [[references/sources/openai-model-selection]]
- [[references/sources/openai-gpt-6-2-prompting]]
- [[references/sources/artificial-analysis-gpt-6-3-astra]]
- [[references/sources/vals-ai-gpt-6-3-astra]]
- [[synthesis/Research: OpenAI GPT-6.2 Astra and GPT-6.2 Sol]]
- [[_raw/_archived/2026-12-17-openai-model-selection]]
- [[_raw/_archived/2026-12-17-openai-codex-models]]
- [[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3]]
- [[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-2]]
- [[_raw/_archived/2026-12-17-openai-whats-new-gpt-6-3-astra]]
- [[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra]]
- [[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra]]
- Secondary, not captured: `https://x.com/OpenAI/status/2131479599213351401`, `https://www.macrumors.com/2026/12/11/openai-gpt-6-3-astra/`.
