---
title: >-
  Routing design provenance: quoted guidance, graded sources and labelled judgments
category: concepts
tags: [provenance, construct-validity, routing]
sources:
  - "url:https://archive.dni.gov/files/documents/ICD/ICD-203.pdf"
  - "url:https://www.rfc-editor.org/rfc/rfc8174"
  - "url:https://www.unicode.org/faq/basic_q.html"
  - "url:https://arxiv.org/abs/2511.04703"
  - "url:https://doi.org/10.6028/NIST.AI.800-2.ipd"
  - "url:https://arxiv.org/abs/2503.14499"
created: 2026-12-03T00:48:32Z
updated: 2026-12-03T00:48:32Z
as_of: 2026-12-03
summary: >-
  How bench-router can keep vendor text, source grades and its own classification rules apart, and test its task tags the way benchmark authors must test theirs.
provenance:
  extracted: 0.5
  inferred: 0.5
  ambiguous: 0.0
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
---

# Routing design provenance: quoted guidance, graded sources and labelled judgments

bench-router mixes three kinds of statements: text quoted from vendors and benchmarks, grades of how trustworthy that text is, and rules the router invented to apply it. Published analytic and measurement standards say how to keep them apart.

## Keep source text and judgment apart

ICD 203 requires analysis to "clearly distinguish statements that convey underlying intelligence information … from statements that convey assumptions or judgments." In bench-router, the `when` text is source information. Sorting a sentence into `start` or `escalation` is a judgment. The guidelines header now presents both as vendor text. See [[references/sources/odni-icd-203]]. ^[inferred]

No standard reads requirement strength out of ordinary prose. RFC 8174 limits MUST, SHOULD and MAY to capitalised keywords; lowercase words "have their normal English meanings." Vendor guides use lowercase prose, so the `start`/`escalation` split stays the router's reading. Recording the deciding phrase ("where your evals show", "reserve for") makes that reading checkable. See [[references/sources/ietf-requirement-keywords]]. ^[inferred]

## Grade sources on more than one dimension

ICD 203 asks for the quality and credibility of sources, including "age and continued currency of information." The `evidence` field has one dimension (official, dataset, name only). It cannot say "primary but stale" or "accurate but from an aggregator." A second field for currency, or for primary versus secondary origin, would match the standard. ^[inferred]

## Treat task tags as measurements

Bean et al. ask benchmark authors to define the phenomenon operationally and to "validate any automated output parsing techniques for accuracy, consistency and bias." NIST lets a benchmark serve as a proxy only when its relation to the objective is documented. bench-router's `detect` rules and semantic tags decide which benchmarks count as evidence, so the same duty applies: report how often a rule agrees with the benchmark's own classifier. See [[references/sources/construct-validity-bean-2025]] and [[references/sources/nist-ai-800-2]]. ^[inferred]

Language tags are one case. Unicode and BCP 47 treat script and language as separate properties, so a Cyrillic or Han share is a hint, not a language identification. See [[references/sources/unicode-script-and-language]]. ^[extracted]

## Describe workload with measurable dimensions

HELM describes a scenario by task, domain (what, when, who) and language; bench-router's task, domain and language axes match that split. For autonomy, METR measures task length as the time human professionals need, which gives the `long_horizon` facet and the `autonomy` workload judgment a published, measurable basis. See [[references/sources/helm]] and [[references/sources/metr-time-horizon]]. ^[inferred]

## Related

- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/task-evidence-mapping]]
- [[concepts/model-effort-selection]]
- [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
