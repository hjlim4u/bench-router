---
title: >-
    OmniCompass
category: entities
tags: [benchmark, hf-official, video, out-of-scope]
sources: ["url:https://huggingface.co/datasets/VCLab-PolyU/OmniCompass", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Omni-modal video grounding and understanding
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# OmniCompass

Omni-modal video grounding and understanding.

From the dataset card (`VCLab-PolyU/OmniCompass`), list API excerpt:

> OmniCompass: A Holistic Benchmark for Omni-Modal Video Grounding and Understanding English | 中文 Xuyang Liu1,2, Shihao Wang1, Xinyu Wei1,2, Minghan Li3, Zeqing Wang1,2, Zuhao Yang4, Zichen Wen5, Lei Zhang1,2 1 The Hong Kong Polytechnic University, 2 OPPO Research Institute 3 Colorado School of Mines, 4 Nanyang Technological University 5 Shanghai Jiao Tong University You can find the latest leaderboard and more …

## Index

```toml
[[unit]]
id = "hf:VCLab-PolyU/OmniCompass"
desc = "Omni-modal video grounding and understanding"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Video grounding; not a CLI-agent delegation target. Leaderboard API (2026-12-03): 26 rows"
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

- <https://huggingface.co/datasets/VCLab-PolyU/OmniCompass>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/VCLab-PolyU__OmniCompass.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
