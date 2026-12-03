---
title: >-
    Jev Decision Index (text)
category: entities
tags: [benchmark, hf-official, decision-models, out-of-scope]
sources: ["url:https://huggingface.co/datasets/multimodalart/decision-index-leaderboard", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Decision models that read a state and a typed question and return a decision; Full = 0.6 × same-skills + 0.4 × new-domains
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Jev Decision Index (text)

Decision models that read a state and a typed question and return a decision; Full = 0.6 × same-skills + 0.4 × new-domains.

From the dataset card (`multimodalart/decision-index-leaderboard`), list API excerpt:

> Decision Index The text board of the Jev Decision Index (Decision Index 0.4.1): models that read a state and a typed question and return a decision. Vision board: multimodalart/decision-index-vision-leaderboard. Tasks (each is its own leaderboard): decision_index: the Decision Index (Full) = 0.6 × same-skills + 0.4 × new-domains, both equated on 21 stock base models. Scores within 0.9 points share a rank. …

## Index

```toml
[[unit]]
id = "hf:multimodalart/decision-index-leaderboard"
desc = "Decision models that read a state and a typed question and return a decision; Full = 0.6 × same-skills + 0.4 × new-domains"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Measures decision models such as the Jev decision provider bench-router uses, not delegated agents; relevant to choosing the decision provider only. Leaderboard API (2026-12-03): 2 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/decision-index-vision]]

## Sources

- <https://huggingface.co/datasets/multimodalart/decision-index-leaderboard>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/multimodalart__decision-index-leaderboard.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
