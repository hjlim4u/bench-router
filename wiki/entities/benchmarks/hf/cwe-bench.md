---
title: >-
    CWE-bench
category: entities
tags: [benchmark, hf-official, coding, security]
sources: ["url:https://huggingface.co/datasets/collinear-ai/cwe-bench", "url:https://huggingface.co/api/datasets?filter=benchmark:official"]
summary: >-
    Defensive audit-and-patch: find and fix one CWE weakness in a codebase without breaking legitimate behavior; 100 tasks, 91 CWE types, 8 languages
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# CWE-bench

Defensive audit-and-patch: find and fix one CWE weakness in a codebase without breaking legitimate behavior; 100 tasks, 91 CWE types, 8 languages.

From the dataset card (`collinear-ai/cwe-bench`), list API excerpt:

> CWE-bench: Defensive Audit-and-Patch Tasks 100 defensive security tasks covering 91 distinct CWE types across 8 languages. In each task an agent is given a codebase containing one security weakness and must find and fix it without breaking the code's normal behavior. A fix is accepted only when the weakness is closed and legitimate behavior is preserved. Grading is fully executable: the reward comes from running …

## Index

```toml
[[unit]]
id = "hf:collinear-ai/cwe-bench"
desc = "Defensive audit-and-patch: find and fix one CWE weakness in a codebase without breaking legitimate behavior; 100 tasks, 91 CWE types, 8 languages"
metric = "index"
status = "current"
adoption = "candidate"
facets = { task = ["repo_coding"] }
reason = "Leaderboard API (2026-12-03): 7 rows, 7 models, 0 verified. Claude, GPT and Gemini profile models do not appear. Grading is executable (exploit inputs plus legitimate cases), which suits patch-producing CLI agents"
evidence = "dataset"
```

## Facets

- [[concepts/facets/task|task]]: repo_coding

## Open Questions

- First listed under `benchmark:official` after 2026-10-17; found by the 2026-12-03 coverage audit. Only the list-API card excerpt and the leaderboard API were read, not the full card or the paper.
- The score scale is not stated in the excerpt, so `metric = "index"` is a placeholder until the card is checked.

## Related benchmarks

- [[entities/benchmarks/hf/swe-bench-pro]]
- [[entities/benchmarks/mg/swe-bench-verified]]
- [[entities/benchmarks/hf/swe-bench-multilingual]]

## Sources

- <https://huggingface.co/datasets/collinear-ai/cwe-bench>
- [[_raw/hf/official-2026-12-03.json]] — card description from the list API, fetched 2026-12-03
- [[_raw/hf/leaderboards/collinear-ai__cwe-bench.json]] — leaderboard API response, fetched 2026-12-03
- [[references/sources/hf-official-benchmarks]] — <https://huggingface.co/api/datasets?filter=benchmark:official>
