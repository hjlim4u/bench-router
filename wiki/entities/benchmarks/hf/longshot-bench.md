---
title: >-
    LongShOTBench
category: entities
tags: [benchmark, hf-official, video, out-of-scope]
sources: ["url:https://huggingface.co/datasets/MBZUAI/longshot-bench", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Long-form omni-modal video understanding: 3,401 single- and multi-turn samples over 274 long videos
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# LongShOTBench

Long-form omni-modal video understanding: 3,401 single- and multi-turn samples over 274 long videos.

From the dataset card (`MBZUAI/longshot-bench`), list API excerpt:

> 🎉 LongShOT has been accepted to NeurIPS 2026! Dataset Summary LongShOTBench is a diagnostic benchmark for long-form omni-modal video understanding, featuring 3,401 intent-driven single- and multi-turn samples (4,882 question-answer turns in total) over 274 long-form videos (~41 min avg, ~188 hours total). Samples probe visual, speech, and ambient-audio reasoning with open-ended questions paired with reference …

## Index

```toml
[[unit]]
id = "hf:MBZUAI/longshot-bench"
desc = "Long-form omni-modal video understanding: 3,401 single- and multi-turn samples over 274 long videos"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Video understanding; not a CLI-agent delegation target. Leaderboard API (2026-12-03): 67 rows"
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

- <https://huggingface.co/datasets/MBZUAI/longshot-bench>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/MBZUAI__longshot-bench.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
