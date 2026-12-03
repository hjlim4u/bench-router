---
title: >-
    Asimov Locomotion Benchmark
category: entities
tags: [benchmark, hf-official, robotics, out-of-scope]
sources: ["url:https://huggingface.co/datasets/Menlo/asimov-locomotion-bench", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    65 short humanoid locomotion scenarios with pushes, slippery floors and terrain, run with seeded actuator delay and joint noise
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Asimov Locomotion Benchmark

65 short humanoid locomotion scenarios with pushes, slippery floors and terrain, run with seeded actuator delay and joint noise.

From the dataset card (`Menlo/asimov-locomotion-bench`), list API excerpt:

> Asimov Locomotion Benchmark Can an Asimov-1 velocity-command locomotion policy stay on its feet? 65 short scenarios (walking across the trained command range, single pushes while standing and walking, sustained pushes, slippery floors, a 100 m lap and terrain: stairs, ramps, scattered boxes and rough tiles), each run several times with seeded actuator delay and joint noise. It is benchmarked through cyclotron, which …

## Index

```toml
[[unit]]
id = "hf:Menlo/asimov-locomotion-bench"
desc = "65 short humanoid locomotion scenarios with pushes, slippery floors and terrain, run with seeded actuator delay and joint noise"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Robot locomotion policies; not language-model work. Leaderboard API (2026-12-03): 3 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/vlabench-primitive-ft-lerobot-video]]

## Sources

- <https://huggingface.co/datasets/Menlo/asimov-locomotion-bench>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/Menlo__asimov-locomotion-bench.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
