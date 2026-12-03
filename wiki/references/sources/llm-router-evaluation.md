---
title: >-
  Evaluating LLM routers: RouteLLM (ICLR 2025), LLMRouterBench (2026) and kNN routing (2025)
category: references
tags: [source, routing, benchmark]
sources:
  - "url:https://arxiv.org/html/2406.18665v4"
  - "url:https://arxiv.org/html/2601.07206"
  - "url:https://arxiv.org/html/2505.12601v1"
source_url: "https://arxiv.org/html/2406.18665v4"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Published routers are validated on held-out benchmarks; under unified evaluation most fail to beat a simple baseline, and kNN over past results matches complex learned routers.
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

# Evaluating LLM routers: RouteLLM (ICLR 2025), LLMRouterBench (2026) and kNN routing (2025)

Three papers on query-level LLM routing.

## Key claims

- Ong et al., RouteLLM: prior work "lacks evidence of out-of-domain generalization," so RouteLLM is evaluated "on several decontaminated public benchmarks." ^[extracted]
- Li et al., LLMRouterBench: "most routing methods collapse to similar performance," and several, including commercial routers, "fail to reliably outperform a simple baseline." The gap to the oracle comes mainly from "model-recall failures." ^[extracted]
- Li, kNN routing: a tuned kNN router "consistently matches or outperforms a wide range of complex learned approaches." ^[extracted]

## What it means for routing

The literature validates a router by whether its choices beat the best single model on held-out tasks. That is the test a task-to-benchmark mapping should pass. Similarity to past tasks with known outcomes is a strong, simple signal. ^[inferred]

## Limitations

These routers learn from per-query outcomes on benchmark items. They do not map tasks to published leaderboard categories, which is bench-router's problem. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
