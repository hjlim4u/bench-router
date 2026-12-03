---
title: >-
  Comparing benchmark scores: comparability, uncertainty and aggregation
category: concepts
tags: [evaluation-methodology, statistics, routing]
sources:
  - "url:https://doi.org/10.6028/NIST.AI.800-2.ipd"
  - "url:https://www.anthropic.com/research/statistical-approach-to-model-evals"
  - "url:https://arxiv.org/abs/2403.04132"
  - "url:https://arxiv.org/abs/2211.09110"
  - "url:https://arxiv.org/abs/2411.12990"
  - "url:https://knowledge-for-policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  What published methodology requires before two benchmark scores can rank models: the same protocol, stated uncertainty, a paired test, and justified weights.
provenance:
  extracted: 0.6
  inferred: 0.4
  ambiguous: 0.0
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
---

# Comparing benchmark scores: comparability, uncertainty and aggregation

A router ranks candidate models by published benchmark scores. Four bodies of guidance say when such a ranking is valid.

## The same protocol

Scores are comparable only when the protocol matches. NIST AI 800-2 states that "the greater the consistency of a protocol between different models or systems, the more comparable results will be." It treats reasoning effort and scaffolding as protocol settings. A breaking benchmark version ends comparability. HELM makes the same point: "the strategy for adapting an LM to a scenario should be controlled for." See [[references/sources/nist-ai-800-2]] and [[references/sources/helm]]. ^[extracted]

bench-router's `PROTOCOL` tuple (suite, version, subset, metric, direction, variant, dataset revision, harness, aggregation, scoring version) follows this rule. NIST also names execution cost: results compare on one scale only when cost is uniform, or when cost is reported next to the score. ^[inferred]

## Stated uncertainty

A difference counts only when it exceeds the measurement noise. NIST asks for standard errors or confidence intervals and for "a statistical test on the paired difference," read with effect size. Anthropic recommends clustered standard errors and paired comparisons; naive errors can understate clustered ones threefold. LMArena replaced online Elo with Bradley-Terry coefficients "for the purpose of statistical estimation" and publishes ranks that account for uncertainty. BetterBench calls significance reporting "necessary." See [[references/sources/anthropic-statistical-evals]], [[references/sources/chatbot-arena-paper]] and [[references/sources/betterbench]]. ^[extracted]

A fixed `meaningful_gap` without a confidence interval is a fixed tie band. It does not scale with sample size or item clustering. ^[inferred]

## Saturation and contamination

NIST says a benchmark saturated in either direction "is not useful" for comparing models, and contaminated results overstate performance on unseen data. BetterBench asks for a public retirement statement. Archiving saturated units therefore has published support. ^[extracted]

## Weights

The OECD/JRC handbook states that "weights are essentially value judgements," that linear aggregation lets a strong indicator offset a weak one, and that sensitivity analysis is a required step. NIST warns against combining distinct constructs "in an arbitrary manner." A fixed benchmark mixture needs a stated rationale and a check that rankings survive other weights. See [[references/sources/oecd-composite-indicators]]. ^[extracted]

## Related

- [[concepts/routing-design-provenance]]
- [[concepts/task-evidence-mapping]]
- [[concepts/model-effort-selection]]
- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
