---
title: >-
  Structure of LLM capabilities: factor and latent-capability studies (Burnell 2023; Ruan 2024; Ho 2025)
category: references
tags: [source, benchmark, statistics]
sources:
  - "url:https://arxiv.org/html/2306.10062v1"
  - "url:https://arxiv.org/abs/2405.10938"
  - "url:https://arxiv.org/html/2512.00193v1"
source_url: "https://arxiv.org/html/2306.10062v1"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Benchmark scores share a few latent capabilities, so evidence transfers between related benchmarks, but rankings can reverse across domains such as coding and multimodal work.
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

# Structure of LLM capabilities: factor and latent-capability studies (Burnell 2023; Ruan 2024; Ho 2025)

Three studies model benchmark scores as a few latent capabilities.

## Key claims

- Burnell et al. (2023): "LLM capabilities are not monolithic." Three factors, "reasoning, comprehension and core language modeling," explain "a high proportion of the variance" across 27 tasks. ^[extracted]
- Ruan, Maddison and Hashimoto (2024): performance is "a function of a low-dimensional capability space." Agent performance "can be precisely predicted from simpler non-agentic benchmarks." ^[extracted]
- Ho et al. (Epoch AI and Google DeepMind, 2025) fit one capability number per model, then caution that "while Model A might be superior to Model B in one domain (e.g., coding), the ranking could be reversed in another domain." ^[extracted]

## What it means for routing

Evidence from a related benchmark carries information, because scores share latent factors. It is weakest where the router needs it most: telling apart frontier models whose rankings flip by domain. ^[inferred]

## Limitations

The populations studied span many model sizes. Strong shared factors over a wide population say little about the order of a few top models (see [[references/sources/benchmark-agreement-testing]]). ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
