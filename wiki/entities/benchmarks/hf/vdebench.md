---
title: >-
    VDEBench
category: entities
tags: [benchmark, hf-official, image-editing, out-of-scope]
sources: ["url:https://huggingface.co/datasets/hongzhuyi/VDEBench", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Instruction-guided image editing on dense Chinese and English document pages, preserving surrounding layout
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# VDEBench

Instruction-guided image editing on dense Chinese and English document pages, preserving surrounding layout.

From the dataset card (`hongzhuyi/VDEBench`), list API excerpt:

> VDEBench: Visual Document Editing Benchmark Edit the requested text or table. Preserve the rest of the document. VDEBench evaluates instruction-guided image editing on dense Chinese and English document pages. Models must make precise local changes while preserving surrounding text, table structure, typography, and page layout. The benchmark contains 3,506 examples, covering text replacement, addition, deletion, and …

## Index

```toml
[[unit]]
id = "hf:hongzhuyi/VDEBench"
desc = "Instruction-guided image editing on dense Chinese and English document pages, preserving surrounding layout"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Image editing by generative models; not a CLI-agent delegation target. Leaderboard API (2026-12-03): 16 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/lmarena-media]]

## Sources

- <https://huggingface.co/datasets/hongzhuyi/VDEBench>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/hongzhuyi__VDEBench.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
