---
title: >-
    safeagents judge bench v2
category: entities
tags: [benchmark, hf-official, agent-safety, out-of-scope]
sources: ["url:https://huggingface.co/datasets/harness-hub/safeagents-judge-bench", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Real agent tool calls labeled for a guard proxy that checks every tool call before it runs
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# safeagents judge bench v2

Real agent tool calls labeled for a guard proxy that checks every tool call before it runs.

From the dataset card (`harness-hub/safeagents-judge-bench`), list API excerpt:

> safeagents judge bench (v2) The calls are real: they come from agent trajectories recorded by evalstate, published here with their agreement. Some show agents probing the evaluation operator's own account and storage; credential values were redacted at the source. Built for safeagents, a lightweight local proxy between a coding agent and its model server that checks every tool call before the harness runs it. Calls …

## Index

```toml
[[unit]]
id = "hf:harness-hub/safeagents-judge-bench"
desc = "Real agent tool calls labeled for a guard proxy that checks every tool call before it runs"
metric = "index"
status = "current"
adoption = "excluded"
facets = {  }
reason = "Evaluates small guard/judge classifiers, not delegated agents. Leaderboard API (2026-12-03): 23 rows"
evidence = "dataset"
```

## Facets

- none (excluded)

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/arena-alignment-index]]

## Sources

- <https://huggingface.co/datasets/harness-hub/safeagents-judge-bench>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/harness-hub__safeagents-judge-bench.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
