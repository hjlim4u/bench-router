---
title: >-
    Modality Maturity Index (MMI)
category: entities
tags: [benchmark, hf-official, multimodal, out-of-scope]
sources: ["url:https://huggingface.co/datasets/facebook/mmi", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    893 human-written prompts across text, image, audio, video and document inputs and outputs, scored by rubrics per output modality
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Modality Maturity Index (MMI)

893 human-written prompts across text, image, audio, video and document inputs and outputs, scored by rubrics per output modality.

From the dataset card (`facebook/mmi`), list API excerpt:

> Modality Maturity Index (MMI) The Modality Maturity Index (MMI) is a benchmark designed to evaluate the multimodal capabilities of LLMs across five modalities and combinations of up to three modalities in both inputs and outputs. It consists of 893 human-written prompts spanning five modalities (text, image, audio, video and document). Each prompt has a set of human-written rubrics for every expected output …

## Index

```toml
[[unit]]
id = "hf:facebook/mmi"
desc = "893 human-written prompts across text, image, audio, video and document inputs and outputs, scored by rubrics per output modality"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Mostly audio, video and image input/output; not a CLI-agent delegation target. Leaderboard API (2026-12-03): 10 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/video-mme-v2]]

## Sources

- <https://huggingface.co/datasets/facebook/mmi>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/facebook__mmi.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
