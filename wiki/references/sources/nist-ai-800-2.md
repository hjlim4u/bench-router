---
title: >-
  NIST AI 800-2 ipd: Practices for Automated Benchmark Evaluations of Language Models
category: references
tags: [source, evaluation-methodology, statistics, standards]
sources:
  - "url:https://doi.org/10.6028/NIST.AI.800-2.ipd"
  - "url:https://www.nist.gov/caisi/guidelines"
source_url: "https://doi.org/10.6028/NIST.AI.800-2.ipd"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  NIST CAISI draft (Jan 2026) on choosing benchmarks for an objective, keeping protocols comparable, and reporting uncertainty with paired tests.
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.67
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-design-authority-excerpts|2026-12-03-design-authority-excerpts]]"
---

# NIST AI 800-2 ipd: Practices for Automated Benchmark Evaluations of Language Models

NIST's Center for AI Standards and Innovation released this initial public draft in January 2026. Comments closed on 2026-03-31. On 2026-12-03 the CAISI guidelines page still listed it as the initial public draft. It covers three stages: defining objectives and selecting benchmarks, implementing and running evaluations, and analysing and reporting results.

## Key claims

- A benchmark's relevance to the evaluation objective must be documented. Coverage should be high and few items irrelevant; a benchmark may be filtered to the relevant subset. ^[extracted]
- A benchmark can be a proxy: it may measure "prerequisites, subparts, or close relations to the task of interest." ^[extracted]
- A benchmark "too hard or too easy to the point of saturating is not useful" for comparing models. Contaminated results may score higher than on unseen data. ^[extracted]
- Comparability grows with "the consistency of a protocol between different models or systems." Reasoning effort and scaffolding are protocol settings. Execution cost should be uniform across systems, unless cost and performance are reported together. ^[extracted]
- A breaking version change marks the point where results "are no longer properly comparable." ^[extracted]
- Statistics should carry uncertainty (standard errors, confidence intervals). Comparisons should use a test on the paired difference and be read "alongside effect size." Aggregates must not combine distinct constructs "in an arbitrary manner." ^[extracted]

## Limitations

It is a draft and may change. It addresses evaluators who run benchmarks, not routers that consume published scores, so its rules apply to bench-router by analogy. ^[inferred]

## Related

- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/routing-design-provenance]]

## Sources

- [[_raw/_archived/2026-12-03-design-authority-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
