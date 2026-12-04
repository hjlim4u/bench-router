---
title: >-
    Physical-Engineering's Last Exam (PLE)
category: entities
tags: [benchmark, hf-official, professional]
sources: ["url:https://huggingface.co/datasets/google/physical-engineerings-last-exam", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Long-horizon engineering deliverables by licensed engineers in 4 disciplines, in workspaces with drawings, specs, solvers and CAD/BIM tools
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# Physical-Engineering's Last Exam (PLE)

Long-horizon engineering deliverables by licensed engineers in 4 disciplines, in workspaces with drawings, specs, solvers and CAD/BIM tools.

From the dataset card (`google/physical-engineerings-last-exam`), list API excerpt:

> Physical-Engineering’s Last Exam (Dev Set) Physical-Engineering’s Last Exam (PLE) is a benchmark of long-horizon engineering tasks built by licensed practicing engineers across 4 disciplines. In each task, an agent works inside a realistic project workspace containing drawings, specifications, spreadsheets, solver scripts, and CAD/BIM or simulation tools to produce engineering deliverables: code, calculations, …

## Index

```toml
[[unit]]
id = "hf:google/physical-engineerings-last-exam"
desc = "Long-horizon engineering deliverables by licensed engineers in 4 disciplines, in workspaces with drawings, specs, solvers and CAD/BIM tools"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["professional_work"], shape = ["long_horizon"] }
reason = "Leaderboard API (2026-12-03): 9 rows, 9 models, 0 verified; open-weight models only (top GLM-5.2 at 26). Claude, GPT and Gemini profile models do not appear. Dev set is gated (auto)"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: professional_work
- [[concepts/facets/shape|shape]]: long_horizon

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/mg/agents-last-exam]]
- [[entities/benchmarks/hf/apex-agents]]

## Sources

- <https://huggingface.co/datasets/google/physical-engineerings-last-exam>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/google__physical-engineerings-last-exam.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
