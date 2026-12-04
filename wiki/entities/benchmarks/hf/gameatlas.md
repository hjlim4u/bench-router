---
title: >-
    GameAtlas
category: entities
tags: [benchmark, hf-official, coding, vision]
sources: ["url:https://huggingface.co/datasets/AllSpark-Research/GameAtlas", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Coding agent reproduces geometry, motion and spatial relationships from visual references in code; 91 verifiable game-development tasks
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# GameAtlas

Coding agent reproduces geometry, motion and spatial relationships from visual references in code; 91 verifiable game-development tasks.

From the dataset card (`AllSpark-Research/GameAtlas`), list API excerpt:

> GameAtlas AllSpark Team · Paper · Project page and interactive examples GameAtlas evaluates how well a coding agent can infer geometry, motion and spatial relationships from visual references and reproduce them through code. Its 91 independently verifiable tasks cover eight disciplines in professional game development. Each task supplies a production context, specifies a deliverable and scores the submitted artifact …

## Index

```toml
[[unit]]
id = "hf:AllSpark-Research/GameAtlas"
desc = "Coding agent reproduces geometry, motion and spatial relationships from visual references in code; 91 verifiable game-development tasks"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["coding", "vision"] }
reason = "Leaderboard API (2026-12-03): 6 rows, 6 models, 0 verified; open-weight models only (top Kimi-K3.1-Pro at 55.89). Claude, GPT and Gemini profile models do not appear. Harbor tasks, so runnable with an agent harness"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: coding, vision

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/swe-bench-multimodal]]
- [[entities/benchmarks/lmarena-webdev]]

## Sources

- <https://huggingface.co/datasets/AllSpark-Research/GameAtlas>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/AllSpark-Research__GameAtlas.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
