---
title: >-
  Anthropic: A statistical approach to model evaluations (2024)
category: references
tags: [source, statistics, evaluation-methodology]
sources:
  - "url:https://www.anthropic.com/research/statistical-approach-to-model-evals"
  - "url:https://arxiv.org/abs/2411.00640"
source_url: "https://www.anthropic.com/research/statistical-approach-to-model-evals"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  Anthropic research post (Nov 2024): report standard errors, cluster them, and compare models with paired differences; scores mean nothing alone.
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.57
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-design-authority-excerpts|2026-12-03-design-authority-excerpts]]"
---

# Anthropic: A statistical approach to model evaluations (2024)

Anthropic published this post on 19 November 2024 with Evan Miller's paper "Adding Error Bars to Evals" (arXiv 2411.00640).

## Key claims

- Report the standard error of the mean with each eval score; a 95% interval is the mean ± 1.96 × SEM. ^[extracted]
- Cluster standard errors on the unit of randomization; clustered errors on popular evals "can be over three times as large as naive standard errors." ^[extracted]
- "Eval scores don't have any meaning on their own"; report pairwise mean differences, standard errors and correlations "whenever two or more models are being compared." ^[extracted]

## Limitations

A lab methodology paper, not a standard. A 2025 position paper argues CLT intervals under-cover on benchmarks with fewer than a few hundred items (seen only in a search summary). ^[ambiguous]

## Related

- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/routing-design-provenance]]

## Sources

- [[_raw/_archived/2026-12-03-design-authority-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
