---
title: >-
    Jev Decision Index (vision)
category: entities
tags: [benchmark, hf-official, decision-models, out-of-scope]
sources: ["url:https://huggingface.co/datasets/multimodalart/decision-index-vision-leaderboard", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Vision board of the Jev Decision Index: decisions over images and screens; public and private vision sets
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Jev Decision Index (vision)

Vision board of the Jev Decision Index: decisions over images and screens; public and private vision sets.

From the dataset card (`multimodalart/decision-index-vision-leaderboard`), list API excerpt:

> Decision Index Vision The vision board of the Jev Decision Index: decisions over images and screens. Text board: multimodalart/decision-index-leaderboard. Tasks (each is its own leaderboard): decision_index_vision: Full = mean of the public and private vision scores. public: the 11 public vision benchmarks. private: the private vision sets (not released; only aggregate scores are published). Images are capped at 1.6 …

## Index

```toml
[[unit]]
id = "hf:multimodalart/decision-index-vision-leaderboard"
desc = "Vision board of the Jev Decision Index: decisions over images and screens; public and private vision sets"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Decision-model evaluation, not delegated agents. Leaderboard API (2026-12-03): 0 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/decision-index]]

## Sources

- <https://huggingface.co/datasets/multimodalart/decision-index-vision-leaderboard>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/multimodalart__decision-index-vision-leaderboard.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
