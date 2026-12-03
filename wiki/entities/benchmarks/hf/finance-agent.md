---
title: >-
    Vals AI Finance Agent v2.1
category: entities
tags: [benchmark, hf-official, agentic, finance]
sources: ["url:https://huggingface.co/datasets/vals-ai/finance_agent", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Agents on core financial analyst tasks with the FAB v2 harness on the reviewed FABv2.1 dataset; public question sample, private full set
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Vals AI Finance Agent v2.1

Agents on core financial analyst tasks with the FAB v2 harness on the reviewed FABv2.1 dataset; public question sample, private full set.

From the dataset card (`vals-ai/finance_agent`), list API excerpt:

> Finance Agent v2.1 leaderboard Evaluating agents on core financial analyst tasks using the FAB v2 harness, on the reviewed FABv2.1 dataset. Each row in leaderboard.csv is one model's score (the methodology page gives its scale) on one task, with its standard error where Vals computed one. questions.csv holds a public sample of the benchmark's questions; the full set stays private. Full results and methodology: …

## Index

```toml
[[unit]]
id = "hf:vals-ai/finance_agent"
desc = "Agents on core financial analyst tasks with the FAB v2 harness on the reviewed FABv2.1 dataset; public question sample, private full set"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["professional_work", "data_analysis"], domain = ["business_finance"] }
reason = "Leaderboard API (2026-12-03): 16 rows, 0 verified; open-weight models only (top DeepSeek-V4.1-Flash at 65.4). Claude, GPT and Gemini profile models do not appear; Vals publishes the full table at vals.ai"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: professional_work, data_analysis
- [[concepts/facets/domain|domain]]: business_finance

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/mg/aa-analyst-agent]]
- [[entities/benchmarks/hf/yc-bench]]

## Sources

- <https://huggingface.co/datasets/vals-ai/finance_agent>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/vals-ai__finance_agent.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
