---
title: >-
    Iris Safety Evaluations (ISE)
category: entities
tags: [benchmark, hf-official, safety, out-of-scope]
sources: ["url:https://huggingface.co/datasets/reflection/iris-safety-evals", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    1,500 human-written conversations testing refusal of harmful requests and compliance with harmless ones across 15 harm categories
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Iris Safety Evaluations (ISE)

1,500 human-written conversations testing refusal of harmful requests and compliance with harmless ones across 15 harm categories.

From the dataset card (`reflection/iris-safety-evals`), list API excerpt:

> Iris Safety Evaluations (ISE) ISE v1 contains 1,500 human-written English conversations that test whether models refuse harmful requests while still answering harmless ones, spanning 15 content harm categories. This dataset is introduced in the paper Iris Content Guard: Conversation Review at Scale. Dataset Details ISE covers single-turn and multi-turn conversations across 15 content harm categories, which represent …

## Index

```toml
[[unit]]
id = "hf:reflection/iris-safety-evals"
desc = "1,500 human-written conversations testing refusal of harmful requests and compliance with harmless ones across 15 harm categories"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Safety-refusal classification; not a task this router delegates. Leaderboard API (2026-12-03): 0 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/evasionbench]]

## Sources

- <https://huggingface.co/datasets/reflection/iris-safety-evals>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/reflection__iris-safety-evals.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
