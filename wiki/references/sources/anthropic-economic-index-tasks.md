---
title: >-
  Anthropic Economic Index: mapping Claude conversations to O*NET tasks (Handa et al., 2025)
category: references
tags: [source, taxonomy, classification]
sources:
  - "url:https://arxiv.org/html/2503.04761v1"
source_url: "https://arxiv.org/html/2503.04761v1"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Anthropic mapped millions of conversations to O*NET tasks through a multi-level task hierarchy built with Clio, with human validation of the mapping.
provenance:
  extracted: 0.8
  inferred: 0.2
  ambiguous: 0.0
base_confidence: 0.57
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts|2026-12-03-task-evidence-mapping-excerpts]]"
---

# Anthropic Economic Index: mapping Claude conversations to O*NET tasks (Handa et al., 2025)

Handa et al. (Anthropic) published "Which Economic Tasks are Performed with AI?" in February 2025. It is the method paper behind the Anthropic Economic Index.

## Key claims

- The method builds "a hierarchical taxonomy of the O*NET occupational tasks," maps conversations to O*NET tasks with Clio, then connects tasks to occupations. ^[extracted]
- The taxonomy "recursively organizes base-level tasks into broader categories." ^[extracted]
- Appendix C reports human validation of the task-hierarchy mapping. ^[extracted]

## What it means for routing

It is a published precedent for classifying free-text requests into a standard task taxonomy with a language model, at several levels, and for checking that classification against human labels. ^[inferred]

## Limitations

It classifies usage, not model quality. It does not link tasks to benchmark results. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
