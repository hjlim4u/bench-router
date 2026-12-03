---
title: >-
  METR: randomized trial of early-2025 AI tools with experienced open-source developers
category: references
tags: [source, agentic, coding, evaluation-methodology]
sources:
  - "url:https://arxiv.org/pdf/2507.09089"
  - "url:https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/"
source_url: "https://arxiv.org/pdf/2507.09089"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  METR's RCT found AI tools slowed experienced developers on their own repositories, which the authors read as evidence that benchmarks may overstate capability in the wild.
provenance:
  extracted: 0.8
  inferred: 0.2
  ambiguous: 0.0
base_confidence: 0.57
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts|2026-12-03-task-evidence-mapping-excerpts]]"
---

# METR: randomized trial of early-2025 AI tools with experienced open-source developers

Becker, Rush, Barnes and Rein (METR) published this randomized controlled trial in July 2025. Developers worked on real issues in large repositories they knew well, with AI allowed or disallowed per task.

## Key claims

- Recent AI systems "slow down experienced open-source developers" in this setting. ^[extracted]
- The slowdown "serves as some evidence that AI capabilities in the wild may be lower than results on commonly used benchmarks may suggest." ^[extracted]

## What it means for routing

It is direct criterion evidence that benchmark results and real-task outcomes can diverge for coding work. A router's own outcome records are the local criterion data that can detect that gap. ^[inferred]

## Limitations

Early-2025 tools, 16 developers, one kind of setting (mature repositories, expert maintainers). The authors do not claim it represents most software work. ^[extracted]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
