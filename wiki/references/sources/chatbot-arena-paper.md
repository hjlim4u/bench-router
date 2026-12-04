---
title: >-
  Chiang et al. (2024): Chatbot Arena, an open platform for evaluating LLMs by human preference
category: references
tags: [source, lmarena, statistics, benchmark]
sources:
  - "url:https://arxiv.org/abs/2403.04132"
source_url: "https://arxiv.org/abs/2403.04132"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  LMArena's methodology paper: Bradley-Terry coefficients replaced online Elo for statistical estimation, and rankings carry uncertainty.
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

# Chiang et al. (2024): Chatbot Arena, an open platform for evaluating LLMs by human preference

The LMSYS/LMArena team's ICML 2024 paper describes how Arena turns pairwise votes into scores.

## Key claims

- Arena moved from the online Elo score to Bradley-Terry coefficients "because the BT coefficients are better for the purpose of statistical estimation." ^[extracted]
- Arena reports "an approximate ranking for each model that accounts for the uncertainty in the estimation of the score." ^[extracted]

## Limitations

Only sections 4 and 5 were read verbatim. ^[extracted]

## Related

- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/routing-design-provenance]]

## Sources

- [[_raw/_archived/2026-12-03-design-authority-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
