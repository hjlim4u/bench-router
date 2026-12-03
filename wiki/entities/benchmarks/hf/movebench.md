---
title: >-
    MoveBench
category: entities
tags: [benchmark, hf-official, health, out-of-scope]
sources: ["url:https://huggingface.co/datasets/KeepaceAI/MoveBench", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Sports and health coaching questions (809 in the full set)
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# MoveBench

Sports and health coaching questions (809 in the full set).

From the dataset card (`KeepaceAI/MoveBench`), list API excerpt:

> MoveBench A sports and health coaching benchmark · MoveBench Team x Capital University of Physical Education and Sports Participation If you'd like to evaluate your model's capabilities in sports and health-related scenarios using the full MoveBench benchmark of 809 questions, we invite you to participate in our evaluation program. Our team of sports science professionals will provide a comprehensive evaluation …

## Index

```toml
[[unit]]
id = "hf:KeepaceAI/MoveBench"
desc = "Sports and health coaching questions (809 in the full set)"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Domain QA outside delegated work; full set only through the authors' program. Leaderboard API (2026-12-03): 0 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/mmlu-pro]]

## Sources

- <https://huggingface.co/datasets/KeepaceAI/MoveBench>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/KeepaceAI__MoveBench.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
