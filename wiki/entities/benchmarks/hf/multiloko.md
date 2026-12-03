---
title: >-
    MultiLoKo
category: entities
tags: [benchmark, hf-official, multilingual, knowledge]
sources: ["url:https://huggingface.co/datasets/facebook/multiloko", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Multilingual local-knowledge questions in 30 languages plus English, sourced separately per language
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# MultiLoKo

Multilingual local-knowledge questions in 30 languages plus English, sourced separately per language.

From the dataset card (`facebook/multiloko`), list API excerpt:

> MultiLoKo: a multilingual local knowledge benchmark for LLMs MultiLoKo is a multilingual knowledge benchmark, covering 30 languages plus English. The questions are separately sourced for each language, with an annotation protocol designed to target locally relevant topics for the respective language. MultiLoKo contains the original data for each language, as well as both human and machine-authored translations of …

## Index

```toml
[[unit]]
id = "hf:facebook/multiloko"
desc = "Multilingual local-knowledge questions in 30 languages plus English, sourced separately per language"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["general"] }
reason = "Leaderboard API (2026-12-03): 8 rows, 8 models, 0 verified. Claude, GPT and Gemini profile models do not appear. The 30 languages are not listed in the card excerpt, so no lang facet is set"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: general

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/mmlu-pro]]

## Sources

- <https://huggingface.co/datasets/facebook/multiloko>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/facebook__multiloko.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
