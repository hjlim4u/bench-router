---
title: >-
  O*NET Content Model (US Department of Labor)
category: references
tags: [source, taxonomy, standards]
sources:
  - "url:https://www.onetcenter.org/content.html"
source_url: "https://www.onetcenter.org/content.html"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  The US occupational database describes work as a hierarchy: generalized, intermediate and detailed work activities, linked to occupation-specific task statements.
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

# O*NET Content Model (US Department of Labor)

O*NET is the US Department of Labor's occupational information system. Its Content Model organises work descriptors into domains.

## Key claims

- Work Activities form a hierarchy that "includes generalized, intermediate, and detailed work activities." ^[extracted]
- The page counts 2,085 detailed work activities and 24,087 links between them and task statements. ^[extracted]
- The 2003 DWA report explains the middle level: broad work activities are "less viable for differentiating nuances," tasks "provide little opportunity for cross-occupation comparisons," and Detailed Work Activities are "an intermediate descriptor that allows cross-occupational matching while preserving differentiation." ^[extracted]
- ILO's ISCO-08 groups occupations by skill level and skill specialization, and splits specialization into field of knowledge, tools, materials and the goods or services produced. ^[extracted]

## What it means for routing

A free-text task can be placed at several levels of one hierarchy. The intermediate level is the one built for matching across different jobs, which is what matching a task to a benchmark needs. When no benchmark covers that level, the next broader level is still a defined, shared category. ISCO's split suggests keeping difficulty (skill level) apart from domain, tools and output. ^[inferred]

## Limitations

O*NET describes human occupations. Coding-agent work maps mostly onto a few computer occupations, so its activity levels are coarse for routing among coding tasks. ^[inferred]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/task-evidence-mapping]]

## Sources

- [[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]] — bounded verbatim excerpts captured 2026-12-03.
- [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] — O*NET DWA report and ISCO-08 passages, verified 2026-12-03.
