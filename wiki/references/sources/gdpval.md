---
title: >-
  GDPval: evaluating models on economically valuable occupational tasks (OpenAI, 2025)
category: references
tags: [source, benchmark, taxonomy]
sources:
  - "url:https://arxiv.org/html/2510.04374v1"
source_url: "https://arxiv.org/html/2510.04374v1"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  OpenAI's occupational benchmark: 44 occupations chosen with O*NET; tasks are fully specified and one-shot, and performance drops when context is removed.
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

# GDPval: evaluating models on economically valuable occupational tasks (OpenAI, 2025)

Patwardhan et al. (OpenAI) released GDPval in October 2025. Professionals in 44 occupations wrote 1,320 tasks, "sourced to cover the majority of Work Activities tracked by O*NET for each occupation."

## Key claims

- The full set has "only 44 occupations and 30 total tasks per occupation," which the authors call "a limited, initial cut of knowledge work tasks." ^[extracted]
- "Tasks are precisely-specified and one-shot, not interactive." The authors add that in real work "it often takes effort to figure out the full context of a task." ^[extracted]
- An under-contextualised variant "demonstrates how model performance degrades with less context." ^[extracted]

## What it means for routing

How completely the task is specified changes measured performance. A benchmark built from fully specified tasks is indirect evidence for an ambiguous request, so context completeness belongs among the matching dimensions. ^[inferred]

## Limitations

Vendor-authored. Its occupation scope covers little software engineering. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
