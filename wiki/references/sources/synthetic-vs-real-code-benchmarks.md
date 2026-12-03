---
title: >-
  Rahman, Khatoonabadi and Shihab: synthetic vs real-world class-level code generation (2025–2026)
category: references
tags: [source, coding, benchmark, validity]
sources:
  - "url:https://arxiv.org/html/2510.26130v3"
source_url: "https://arxiv.org/html/2510.26130v3"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Seven LLMs scored 84–89% on synthetic class-level coding tasks but 25–34% on real-world classes, so synthetic code benchmarks are weak evidence for repository work.
provenance:
  extracted: 0.8
  inferred: 0.2
  ambiguous: 0.0
base_confidence: 0.47
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts|2026-12-03-task-evidence-mapping-gemini-verified-excerpts]]"
---

# Rahman, Khatoonabadi and Shihab: synthetic vs real-world class-level code generation

The paper ("Beyond Synthetic Benchmarks", arXiv 2510.26130, v3) builds 400 Python classes from real open-source repositories, split into classes seen and unseen before each model's training cutoff. A delegated Gemini run found it; the passage was verified on the page.

## Key claims

- Seven state-of-the-art LLMs reach "84–89% correctness on synthetic tasks" but "only 25–34% on real-world classes." ^[extracted]
- The gap shows "minimal distinction between seen and unseen codebases," so contamination does not explain it. ^[extracted]

## What it means for routing

This is criterion evidence that a self-contained code benchmark is indirect for multi-file repository work, which is most of what a coding agent receives. A self-contained benchmark should rank below a repository-level benchmark as evidence for repository tasks. ^[inferred]

## Limitations

Preprint (v3 is described as an Empirical Software Engineering paper but was not checked there); Python classes only; only the abstract was read. ^[extracted]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]
- [[references/sources/metr-developer-productivity-rct]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] — verified 2026-12-03.
