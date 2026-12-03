---
title: >-
    SynthDCB
category: entities
tags: [benchmark, hf-official, agentic, tools]
sources: ["url:https://huggingface.co/datasets/X-LANCE/SynthDCB", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Device control benchmarking in executable worlds distilled from device knowledge (e.g. a robot vacuum protocol), with verified deterministic tasks
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# SynthDCB

Device control benchmarking in executable worlds distilled from device knowledge (e.g. a robot vacuum protocol), with verified deterministic tasks.

From the dataset card (`X-LANCE/SynthDCB`), list API excerpt:

> SynthDCB: World Distillation for Scalable Device Control Benchmarking 🌍 World Distillation An automated harness that distills device knowledge into executable worlds and verified, deterministic tasks, enabling on-demand simulation construction and evaluation of emerging industrial capabilities. ⚡ Parallel, fast, and token-efficient: three domains built within hours; RobotVacuum construction based on a real protocol …

## Index

```toml
[[unit]]
id = "hf:X-LANCE/SynthDCB"
desc = "Device control benchmarking in executable worlds distilled from device knowledge (e.g. a robot vacuum protocol), with verified deterministic tasks"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["multi_tool"] }
reason = "Leaderboard API (2026-12-03): 11 rows, 0 verified. Claude, GPT and Gemini profile models do not appear. The task facet is inferred from the card excerpt only"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: multi_tool

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/mg/toolathlon-verified]]

## Sources

- <https://huggingface.co/datasets/X-LANCE/SynthDCB>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/X-LANCE__SynthDCB.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
