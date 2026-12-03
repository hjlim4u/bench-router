---
title: >-
  Research: Authoritative Grounds for bench-router Design Rules
category: synthesis
tags: [evaluation-methodology, provenance, routing, standards, research]
sources:
  - "[[_raw/_archived/2026-12-03-design-authority-excerpts]]"
  - "[[_raw/_archived/2026-12-03-design-rules-gemini-verified-excerpts]]"
  - "[[references/sources/nist-ai-800-2]]"
  - "[[references/sources/nist-ai-800-3]]"
  - "[[references/sources/oecd-composite-indicators]]"
  - "[[references/sources/odni-icd-203]]"
  - "[[references/sources/anthropic-statistical-evals]]"
  - "[[references/sources/chatbot-arena-paper]]"
  - "[[references/sources/helm]]"
  - "[[references/sources/betterbench]]"
  - "[[references/sources/construct-validity-bean-2025]]"
  - "[[references/sources/metr-time-horizon]]"
  - "[[references/sources/unicode-script-and-language]]"
  - "[[references/sources/ietf-requirement-keywords]]"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Ten rules bench-router designed itself, checked against standards bodies and evaluation methodology. Most are supported or refined; script-based language tagging and single-axis source grading are contradicted.
provenance:
  extracted: 0.5
  inferred: 0.5
  ambiguous: 0.0
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
---

# Research: Authoritative Grounds for bench-router Design Rules

## Overview

An audit on 2026-12-03 found that bench-router's values and quoted text come from official vendor and benchmark documents, but ten of its rules were the project's own design. This research looked for guidance from standards bodies, government agencies and established evaluation methodology on each rule. Two passes ran in parallel: one in this session, and one delegated through bench-router to Gemini 4 Hydrogen at high effort. Every passage taken from the delegated run was re-downloaded and string-matched before use.

This pass started from the existing rules, so it tests them; it does not derive them. The open question of how tasks should map to benchmark evidence is answered separately in [[synthesis/Research: Task-to-Benchmark Evidence Mapping]].

## Key Findings

| Rule | Verdict | Main authority |
|---|---|---|
| R1 `start` vs `escalation` read from vendor prose | refines | RFC 8174: lowercase "should" has its "normal English meanings," so the split is the router's reading and should record the deciding phrase. ISO Directives Part 2 separates instructions, recommendations and requirements by verbal form, but only in drafted standards. [[references/sources/ietf-requirement-keywords]] |
| R2 six task axes | refines | HELM describes scenarios by task, domain and language. The OECD AI classification adds context dimensions, including autonomy and human oversight. [[references/sources/helm]] |
| R3 language from script share | **contradicts** | UAX #24: Russian, Ukrainian and Serbian share Cyrillic, and block ranges are a "simplistic substitute for script identity." `lang.md` maps any Cyrillic share to `ru`; `evidence.py` checks one range per script. [[references/sources/unicode-script-and-language]] |
| R4 cheap `detect` proxies | refines | Bean et al.: validate automated parsing "for accuracy, consistency and bias." NIST AI 100-1: measurement can be "oversimplified." Report agreement with the benchmark's own classifier. [[references/sources/construct-validity-bean-2025]] |
| R5 `evidence` grade | **contradicts** | ICD 203 grades sources on several dimensions, including currency. BetterBench excludes "third-party information that was not released by the benchmark developers." Aggregator text should not grade `official`. [[references/sources/odni-icd-203]] |
| R6 lifecycle and archiving | supports | NIST AI 800-2: a saturated benchmark "is not useful" for comparison. BetterBench asks for a retirement statement. [[references/sources/betterbench]] |
| R7 `PROTOCOL` equality | supports | NIST AI 800-2 comparability principle; HELM standardization; BetterBench versioning. [[references/sources/nist-ai-800-2]] |
| R8 fixed `meaningful_gap`, 0.8 cutoff | **contradicts** | Anthropic: report standard errors and paired differences. NIST AI 800-3: differences significant on a benchmark can vanish for related items. BetterBench: users "must know the intra-model variance." [[references/sources/nist-ai-800-3]] |
| R9 fixed category weights | refines | OECD/JRC: weights "are essentially value judgements" and "need to be made explicit and transparent"; sensitivity analysis is required. [[references/sources/oecd-composite-indicators]] |
| R10 four workload judgments | refines | METR measures task length in human time, which gives `autonomy` a measurable scale. No authority defines the four-judgment rubric itself. [[references/sources/metr-time-horizon]] |

Where R3 and R8 are concerned, code was checked: `wiki/concepts/facets/lang.md:48-50` tags `ru` from `rule:script(cyrillic)`, and `bench_router/evidence.py:23` lists one Unicode range per script. ^[extracted]

## Core Concepts

- [[concepts/evaluation-comparability-and-uncertainty]] — comparability, uncertainty, saturation and weights.
- [[concepts/routing-design-provenance]] — keeping quoted guidance, source grades and the router's own judgments apart.
- [[concepts/task-evidence-mapping]] — validity, directness and certainty for task-to-benchmark mapping.

## Entities & Tools

No new entity pages. The authorities are recorded as source pages below.

## Contradictions & Open Questions

The delegated run overreached in four places, so those readings are not used:

- It applied RFC 2119's capitalised SHOULD to lowercase vendor prose, which its own RFC 8174 quote rules out.
- It cited the ISO "exterior source" passage as Clause 8.4; it is in Clause 5. It is also a drafting rule for standards, not a source-grading rule.
- It read Perlitz et al.'s "aggregation is not needed for validity" (HELM subscenarios) as grounds to drop composite weights.
- It used a Chatbot Arena topic-cluster win-rate experiment as grounds for keeping semantic tagging primary.

Open: no authority defines the `clarity`, `reasoning`, `autonomy` and `deliverable` rubric, the 0.8 relevance cutoff or the per-benchmark `meaningful_gap` values. These stay project judgments until calibrated on labelled data. ^[inferred]

## Sources Consulted

- [[references/sources/nist-ai-800-2]]
- [[references/sources/nist-ai-800-3]]
- [[references/sources/oecd-composite-indicators]]
- [[references/sources/odni-icd-203]]
- [[references/sources/anthropic-statistical-evals]]
- [[references/sources/chatbot-arena-paper]]
- [[references/sources/helm]]
- [[references/sources/betterbench]]
- [[references/sources/construct-validity-bean-2025]]
- [[references/sources/metr-time-horizon]]
- [[references/sources/unicode-script-and-language]]
- [[references/sources/ietf-requirement-keywords]]
- [[_raw/_archived/2026-12-03-design-authority-excerpts]] — this session's captures.
- [[_raw/_archived/2026-12-03-design-rules-gemini-verified-excerpts]] — delegated-run passages that passed verification (UAX #24, W3C, ISO Directives, OECD AI classification, BetterBench, NIST AI 600-1 and 100-1, JRC Step 6).
