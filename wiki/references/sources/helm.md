---
title: >-
  Liang et al. (2023): Holistic Evaluation of Language Models (HELM)
category: references
tags: [source, taxonomy, evaluation-methodology]
sources:
  - "url:https://arxiv.org/abs/2211.09110"
source_url: "https://arxiv.org/abs/2211.09110"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  Stanford CRFM's HELM: a scenario taxonomy of task, domain (what, when, who) and language, and evaluation of every model under the same conditions.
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

# Liang et al. (2023): Holistic Evaluation of Language Models (HELM)

HELM was published in TMLR (08/2023) by Stanford CRFM.

## Key claims

- Scenarios are taxonomized by "(i) a task … which characterizes what we want a system to do; (ii) a domain," plus language. ^[extracted]
- Domains are decomposed into "3 W's": what (genre), when (time period), who (demographic group). ^[extracted]
- "In order to meaningfully compare different LMs, the strategy for adapting an LM to a scenario should be controlled for." ^[extracted]

## Limitations

HELM classifies benchmark scenarios, not incoming user requests. Applying its axes to tasks is an analogy. ^[inferred]

## Related

- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/routing-design-provenance]]

## Sources

- [[_raw/_archived/2026-12-03-design-authority-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
