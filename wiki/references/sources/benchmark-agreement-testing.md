---
title: >-
  Perlitz et al. (IBM Research): benchmark agreement testing (arXiv 2407.13696; NeurIPS 2025)
category: references
tags: [source, benchmark, evaluation-methodology]
sources:
  - "url:https://arxiv.org/html/2407.13696v2"
source_url: "https://arxiv.org/html/2407.13696v2"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Agreement between two benchmarks depends on the reference benchmark and on which models are compared; benchmarks that agree over all models can disagree over the top few.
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

# Perlitz et al. (IBM Research): benchmark agreement testing (arXiv 2407.13696; NeurIPS 2025)

Perlitz et al. (IBM Research) study benchmark agreement testing: checking a benchmark against others by correlating model rankings. The arXiv v2 read here is titled "Do These LLM Benchmarks Agree? Fixing Benchmark Evaluation with BenchBench"; the NeurIPS 2025 version is titled "Benchmark Agreement Testing Done Right."

## Key claims

- Different model subsets produce "substantially different correlation scores." Two benchmarks can "show high agreement across a wide range of models, while agreement over a few top-ranked models remains low." ^[extracted]
- Agreement "significantly" varies across appropriate reference benchmarks. ^[extracted]

## What it means for routing

A router chooses among a few frontier models. Evidence that one benchmark tracks another, or tracks real work, must hold among those top models. Agreement over a broad model population does not show that. ^[inferred]

## Limitations

It concerns benchmark-to-benchmark agreement, not benchmark-to-task validity. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
