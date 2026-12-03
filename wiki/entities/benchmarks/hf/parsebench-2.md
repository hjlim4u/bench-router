---
title: >-
    ParseBench-2
category: entities
tags: [benchmark, hf-official, document, ocr]
sources: ["url:https://huggingface.co/datasets/llamaindex/ParseBench-2", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Document parsing over real-world documents with severity-aware metrics across six dimensions: text, formatting, tables, charts, layout grounding and more
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# ParseBench-2

Document parsing over real-world documents with severity-aware metrics across six dimensions: text, formatting, tables, charts, layout grounding and more.

From the dataset card (`llamaindex/ParseBench-2`), list API excerpt:

> ParseBench-2 Quick links: [🌐 Website] [📜 Paper] [💻 Code] [📦 ParseBench-1] ParseBench-2 is a document parsing benchmark that combines broad coverage of real-world documents with severity-aware metrics. It has the following characteristics: Six capability dimensions. Text, formatting, tables, charts, visual grounding (layout) and forms. The new Forms dimension covers 600 form pages. Severity-aware metrics. Each page …

## Index

```toml
[[unit]]
id = "hf:llamaindex/ParseBench-2"
desc = "Document parsing over real-world documents with severity-aware metrics across six dimensions: text, formatting, tables, charts, layout grounding and more"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["ocr_parse", "document"] }
reason = "Leaderboard API (2026-12-03): 21 rows, 0 verified. Claude, GPT and Gemini profile models do not appear. Successor of ParseBench; rows are parsing pipelines, so a score says little about an arbitrary CLI agent (same caveat as [[entities/benchmarks/hf/parsebench]])"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: ocr_parse, document

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/parsebench]]
- [[entities/benchmarks/hf/olmocr-bench]]
- [[entities/benchmarks/hf/real5-omnidocbench]]

## Sources

- <https://huggingface.co/datasets/llamaindex/ParseBench-2>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/llamaindex__ParseBench-2.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
