---
title: >-
  Artificial Analysis: GPT-6.3 Astra Evaluation
category: references
tags: [source, artificial-analysis, gpt-6.3, astra, benchmarks]
sources:
  - "url:https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence"
source_url: "https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence"
created: 2026-12-17T06:30:00Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  Independent Artificial Analysis evaluation of GPT-6.3 Astra: Intelligence Index 64 at max (#2), $6.13 per task, Coding Agent Index 55, Terminal-Bench-Science 83%, hallucination rate 64%, and persistent reasoning at 63.
provenance:
  extracted: 1.0
  inferred: 0.0
  ambiguous: 0.0
base_confidence: 0.52
lifecycle: draft
lifecycle_changed: 2026-12-17
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra|2026-12-17-artificial-analysis-gpt-6-3-astra]]"
---

# Artificial Analysis: GPT-6.3 Astra Evaluation

Published 2026-12-11, Artificial Analysis titles its article "OpenAI's GPT-6.3 Astra is 1 point behind Claude Fable 5.2 at ~4x lower Cost per Task". ^[extracted]

## Pricing

"Below 272K input tokens, GPT-6.3 Astra is priced at $8/$40, same as GPT-6.2 Astra. GPT-6.3 Astra uses tiered pricing, with requests above 272K input tokens priced at $16/$60 (2× input, 1.5× output), applied to the full request." ^[extracted]

## Key benchmark results

- **AA Intelligence Index v5**: GPT-6.3 Astra (`max`) scores **64**, +2 over GPT-6.2 Astra, **#2** behind Claude Fable 5.2 (**65**) and ahead of Gemini 4 Neon (**62**). The gain costs "only ~4k extra output tokens per task"; Claude Fable 5.2 "spends ~230k more output tokens per task than GPT-6.3 Astra for its 1-point lead". ^[extracted]
- **Cost per Task (Intelligence Index, `max`)**: **$6.13** vs **$26.54** for Claude Fable 5.2 and **$6.44** for Gemini 4 Neon. Cache reads and writes account for $4.28 of it, reasoning and answer tokens for $1.79. Four of its effort levels sit on the Cost per Task Pareto frontier, and it uses ~6x fewer output tokens than Fable 5.2. ^[extracted]
- **Terminal-Bench-Science 0.1**: **83%**, #1; OpenAI holds the top two places with GPT-6.2 Astra at 78%. ^[extracted]
- **AA-Briefcase**: Elo **1755**, +113, "the highest of any non-Anthropic model". ^[extracted]
- **FrontierCode-AA 2.0**: "48%, 1 point behind Claude Fable 5.2". ^[extracted]
- **AA Coding Agent Index**: Codex with GPT-6.3 Astra (`max`) gains 2 points to **55**, moving from 7th to **5th**. Antigravity CLI with Gemini 4 Neon (59) and Claude Code with Claude Fable 5.2 (58) still lead. ^[extracted]
- **Other Intelligence Index components**: second to Claude Fable 5.2 in CritPt v2 (hard subset) (72% vs 77%) and HLE-Diamond (74% vs 80%); trails Gemini 4 Neon in AutomationBench-AA (76% vs 79%), down 1 point. ^[extracted]

## Weaker spots

- **AA-Omniscience hallucination rate**: **64%**, up 5 points, above GPT-6.2 Astra and Claude Fable 5.2 (59%). "GPT-6.3 Astra knows slightly less than GPT-6.2 Astra but abstains less often, so more of its answers are confident guesses that turn out to be wrong." ^[extracted]

## Persistent reasoning

- "Persistent reasoning replaces effort levels and lets the model work on a task for up to 24 hours. GPT-6.3 Astra scores 63 in this mode, between xhigh and max, at 3x the cost of max." ^[extracted]
- AA set the deadline to each evaluation's time limit, "often below the 24-hour maximum, so these results don't test the mode's longest runs." ^[extracted]
- Biggest gain in coding: FrontierCode-AA 2.0 within the Coding Agent Index, Codex with GPT-6.3 Astra scores **48** in persistent reasoning, up 3 from `max` (45), 1 point behind Claude Code with Claude Fable 5.2 (49). ^[extracted]
- Not everywhere: Terminal-Bench-Science **79%** in persistent reasoning, 4 points below `max` (83%). ^[extracted]

## Personality

AA-PersonalityBench percentiles vs GPT-6.2 Astra: Warmth 63rd → 81st, Imagination 59th → 83rd, transparency 33rd → 47th, informativeness 27th → 41st; Expressiveness and Conviction unchanged; slop 6th → 9th. ^[extracted]

## Open questions

- The key takeaway gives FrontierCode-AA 2.0 as 48% "1 point behind Claude Fable 5.2", while the persistent-reasoning paragraph gives Codex with GPT-6.3 Astra 45 at `max` and 48 in persistent reasoning. The capture does not say which configuration the 48% headline uses.
- The capture names no per-effort Intelligence Index scores other than `max` (64) and persistent (63).

## Related

- [[references/openai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-3-release]]
- [[references/sources/vals-ai-gpt-6-3-astra]]
- [[references/sources/artificial-analysis-methodology]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]

## Sources

- [[_raw/_archived/2026-12-17-artificial-analysis-gpt-6-3-astra]] — verbatim article body, captured 2026-12-17.
