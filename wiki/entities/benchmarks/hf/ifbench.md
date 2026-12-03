---
title: >-
    IFBench
category: entities
tags: [benchmark, hf-official, instruction-following]
sources: ["url:https://huggingface.co/datasets/allenai/IFBench_test", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Verifiable instruction following with out-of-distribution constraints (Pyatkin et al., Generalizing Verifiable Instruction Following)
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# IFBench

Verifiable instruction following with out-of-distribution constraints (Pyatkin et al., Generalizing Verifiable Instruction Following).

From the dataset card (`allenai/IFBench_test`), list API excerpt:

> License This dataset is licensed under ODC-BY-1.0. It is intended for research and educational use in accordance with Ai2's Responsible Use Guidelines. This dataset includes output data generated from third party models that are subject to separate terms governing their use. Citation Please cite: @misc{pyatkin2025generalizing, title={Generalizing Verifiable Instruction Following}, author={Valentina Pyatkin and …

## Index

```toml
[[unit]]
id = "hf:allenai/IFBench_test"
desc = "Verifiable instruction following with out-of-distribution constraints (Pyatkin et al., Generalizing Verifiable Instruction Following)"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["instruction_following"] }
reason = "Leaderboard API (2026-12-03): 29 rows, 0 verified; sources include EvalEval and model technical reports. Claude, GPT and Gemini profile models do not appear"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: instruction_following

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/ifstruct-v1-0]]

## Sources

- <https://huggingface.co/datasets/allenai/IFBench_test>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/allenai__IFBench_test.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
