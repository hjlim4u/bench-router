---
title: >-
  NIST AI 800-3: Expanding the AI Evaluation Toolbox with Statistical Models (February 2026)
category: references
tags: [source, statistics, standards, evaluation-methodology]
sources:
  - "url:https://doi.org/10.6028/NIST.AI.800-3"
  - "url:https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-3.pdf"
source_url: "https://doi.org/10.6028/NIST.AI.800-3"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  NIST CAISI separates benchmark accuracy from generalized accuracy over related items; differences significant on a benchmark can vanish once item selection is counted.
provenance:
  extracted: 0.8
  inferred: 0.2
  ambiguous: 0.0
base_confidence: 0.67
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts|2026-12-03-task-evidence-mapping-excerpts]]"
---

# NIST AI 800-3: Expanding the AI Evaluation Toolbox with Statistical Models (February 2026)

Keller, Kwegyir-Aggrey, Steed, Rao, Sharp and Bergman (NIST CAISI and the Statistical Engineering Division) published this report in February 2026. The earlier research round listed it as not read.

## Key claims

- It defines "benchmark accuracy, or performance conditioned on a fixed benchmark; and generalized accuracy, performance on the superpopulation of related test items." ^[extracted]
- Generalized-accuracy intervals are wider, and "some pairs of LLMs may have significantly different benchmark accuracy but not generalized accuracy." ^[extracted]

## What it means for routing

A router wants generalized accuracy: performance on the router's tasks, which resemble the benchmark items but are not those items. Benchmark-accuracy intervals understate that uncertainty, so a lead that is significant on the benchmark may be a tie for routing. ^[inferred]

## Limitations

The method needs item-level results, which most public leaderboards do not publish. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
