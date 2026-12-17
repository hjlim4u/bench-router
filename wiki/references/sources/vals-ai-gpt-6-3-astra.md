---
title: >-
  Vals AI: GPT-6.3 Astra Benchmarks
category: references
tags: [source, vals-ai, gpt-6.3, astra, benchmarks]
sources:
  - "url:https://www.vals.ai/models/openai_gpt-6.3-astra"
source_url: "https://www.vals.ai/models/openai_gpt-6.3-astra"
created: 2026-12-17T06:30:00Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  Independent Vals AI evaluation of GPT-6.3 Astra at max effort across 27 leaderboards (Vals Index 71.74% #1/35, Vals Science Index #1, Terminal-Bench 4.1 #1/44, SWE-bench Multimodal #14/25).
provenance:
  extracted: 1.0
  inferred: 0.0
  ambiguous: 0.0
base_confidence: 0.52
lifecycle: draft
lifecycle_changed: 2026-12-17
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra|2026-12-17-vals-ai-gpt-6-3-astra]]"
---

# Vals AI: GPT-6.3 Astra Benchmarks

Evaluated with the default OpenAI provider settings (`reasoning_effort: max`, max output tokens 128,000; temperature, top P and top K default). **GPT-6.3 Astra** ranks **#1 of 35** models on the **Vals Index v2.3** at **71.74% ± 1.13** ($19.70/test, 56 min 38 s latency), up from 66.91% for GPT-6.2 Astra. Vals lists a 1M context window, 128k max output tokens, and $8.00/$40.00 token costs. ^[extracted]

## Leaderboard results (2026-12-11 update)

| Benchmark | Score (±95% CI) | Rank |
|---|---|---|
| **Vals Index** | 71.74% ± 1.13 | #1 / 35 |
| **Vals Finance Index** | 62.32% ± 1.43 | #10 / 53 |
| **Vals Legal Index** | 75.46% ± 1.84 | #10 / 45 |
| **Vals Science Index** | 73.83% ± 2.34 | #1 / 33 |
| Access to Justice Benchmark | 69.13% ± 0.74 | #20 / 25 |
| Code Migration v1.1 | 91.83% ± 0.98 | #1 / 33 |
| EMB v1.1 | 78.23% ± 2.37 | #1 / 55 |
| Finance Agent v2.1 | 65.95% ± 2.02 | #11 / 54 |
| Immigration | 68.61% ± 1.48 | #8 / 27 |
| Legal Research Bench v2 | 58.17% ± 3.43 | #8 / 48 |
| MedScribe | 88.54% ± 1.87 | #14 / 113 |
| MysteryMechanism | 60.81% ± 3.28 | #1 / 39 |
| SAGE | 93.50% ± 1.07 | #1 / 32 |
| Public Benefits Bench v1.1 | 65.36% ± 1.24 | #23 / 52 |
| SRE Bench | 82.06% ± 2.38 | #1 / 40 |
| Tax Agent Bench | 31.03% ± 3.33 | #40 / 99 |
| Vibe Code Bench 1-100 v1.1 | 49.28% ± 5.30 | #3 / 13 |
| Vibe Code Bench v1.1.1 | 85.22% ± 2.62 | #1 / 58 |
| BioMysteryBench | 79.26% ± 4.07 | #8 / 39 |
| HLAB-Vals-1.1 | 17.08% ± 3.10 | #13 / 52 |
| Autoform-Hard | 91.07% ± 3.85 | #1 / 11 |
| IOI | 94.44% ± 5.56 | #5 / 49 |
| LegalBench | 89.12% ± 0.37 | #1 / 153 |
| ProgramBench | 18.50% ± 2.75 | #2 / 69 |
| SWE-bench Multimodal | 43.13% ± 2.26 | #14 / 25 |
| Terminal-Bench 4.1 | 71.72% ± 5.30 | #1 / 44 |
| Terminal-Bench-Science | 81.43% ± 4.68 | #1 / 52 |

Vals notes: "Some benchmarks may use different provider and parameters." ^[extracted]

## Vals summary of the release

- #1 across all three coding benchmarks on the Vals Index: Terminal-Bench 4.1, Vibe Code Bench v1.1.1, and Code Migration v1.1, plus #1 on SRE-Bench. ^[extracted]
- #1 on the Vals Science Index, including Terminal-Bench-Science and MysteryMechanism. ^[extracted]
- Weak spots in the table: Tax Agent Bench (#40/99), Public Benefits Bench v1.1 (#23/52), SWE-bench Multimodal (#14/25). ^[extracted]

## Limits

The capture omits Pareto-frontier flags, so this page does not record them. Vals' input-modality list says "Video input not supported", which reflects the Vals evaluation setup, not OpenAI's statement that the API supports video understanding. ^[inferred]

## Related

- [[references/openai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-3-release]]
- [[references/sources/artificial-analysis-gpt-6-3-astra]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]

## Sources

- [[_raw/_archived/2026-12-17-vals-ai-gpt-6-3-astra]] — model summary, 27 benchmark scores with ranks, settings, and the 2026-12-11 update, captured 2026-12-17.
