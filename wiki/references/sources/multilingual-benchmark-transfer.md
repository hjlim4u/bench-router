---
title: >-
  Language as an evidence dimension: MultiLoKo (Meta, 2025) and 2,000+ multilingual benchmarks (Wu et al., 2025)
category: references
tags: [source, multilingual, benchmark]
sources:
  - "url:https://arxiv.org/html/2504.10356v2"
  - "url:https://arxiv.org/html/2504.15521v1"
source_url: "https://arxiv.org/html/2504.10356v2"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Knowledge transfers imperfectly between languages, and translated benchmarks track local human judgments worse than benchmarks written in the language.
provenance:
  extracted: 0.8
  inferred: 0.2
  ambiguous: 0.0
base_confidence: 0.52
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts|2026-12-03-task-evidence-mapping-excerpts]]"
---

# Language as an evidence dimension: MultiLoKo (Meta, 2025) and 2,000+ multilingual benchmarks (Wu et al., 2025)

Two 2025 studies measure how results move across languages.

## Key claims

- Hupkes and Bogoychev (Meta), MultiLoKo: the question language has "a substantial effect," "indicating suboptimal knowledge transfer between languages." Local versus English-translated data can differ by "more than 20 points for the best performing models." ^[extracted]
- Wu et al., review of 2,000+ multilingual benchmarks: localized benchmarks align better with local human judgments (0.68) "than their translated counterparts (0.47)." ^[extracted]

## What it means for routing

English-only results are indirect evidence for a Korean or Japanese task, and translated benchmarks are less direct than native ones. Language is a directness dimension, not just a filter. ^[inferred]

## Limitations

Knowledge and QA tasks, not coding agents. How much the language gap matters for code tasks whose instructions are non-English was not found. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
