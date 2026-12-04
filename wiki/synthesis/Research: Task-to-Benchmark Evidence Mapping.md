---
title: >-
  Research: Task-to-Benchmark Evidence Mapping
category: synthesis
tags: [evaluation-methodology, validity, routing, taxonomy, research]
sources:
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-excerpts]]"
  - "[[references/sources/aera-testing-standards]]"
  - "[[references/sources/grade-certainty-of-evidence]]"
  - "[[references/sources/onet-content-model]]"
  - "[[references/sources/anthropic-economic-index-tasks]]"
  - "[[references/sources/gdpval]]"
  - "[[references/sources/metr-developer-productivity-rct]]"
  - "[[references/sources/benchmark-predictive-validity]]"
  - "[[references/sources/nist-ai-800-3]]"
  - "[[references/sources/benchmark-agreement-testing]]"
  - "[[references/sources/llm-capability-structure]]"
  - "[[references/sources/multilingual-benchmark-transfer]]"
  - "[[references/sources/llm-router-evaluation]]"
  - "[[references/sources/synthetic-vs-real-code-benchmarks]]"
  - "[[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]]"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  Open research on which benchmark results should count as evidence for a delegated task. Testing standards and GRADE give a validity-plus-directness model; LLM studies show transfer is task-dependent.
provenance:
  extracted: 0.45
  inferred: 0.55
  ambiguous: 0.0
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
---

# Research: Task-to-Benchmark Evidence Mapping

## Overview

This research did not start from bench-router's current design. It asked five open questions: how authorities describe work, what makes a test score evidence for a task, how to discount partial matches, how to combine evidence of mixed relevance, and how published LLM routers validate their choices. Two passes ran in parallel, one in this session and one delegated to Gemini 4 Hydrogen at high effort, and the delegated passages were verified before use.

The fields that have solved this problem in their own settings are psychological testing and evidence-based medicine. Their shared answer: relevance is a property of a use, judged dimension by dimension, graded in ordinal steps, and confirmed against real outcomes. LLM-specific studies add that transfer between benchmarks and real work is task-dependent and weakest among top models.

## Key Findings

**Q1 Describing work.**

- O*NET describes work as a hierarchy of generalized, intermediate and detailed activities. Its intermediate level, Detailed Work Activities, exists to allow "cross-occupational matching while preserving differentiation." ILO's ISCO-08 separates skill level from skill specialization (field, tools, materials, outputs). [[references/sources/onet-content-model]] ^[extracted]
- Anthropic mapped conversations onto O*NET tasks through a multi-level taxonomy built with a language model and checked the mapping against human labels. [[references/sources/anthropic-economic-index-tasks]] ^[extracted]
- HELM uses task, domain and language. METR uses human completion time. GDPval shows that context completeness changes measured performance. [[references/sources/helm]], [[references/sources/metr-time-horizon]], [[references/sources/gdpval]] ^[extracted]

**Q2 Benchmark-to-task validity.**

- Validity is support for "interpretations of test scores for proposed uses." Evidence for one use does not carry to another. Content evidence and criterion evidence are separate sources. [[references/sources/aera-testing-standards]] ^[extracted]
- Benchmark results can overstate real-world capability: METR's trial found experienced developers slowed by AI tools despite strong benchmark results. [[references/sources/metr-developer-productivity-rct]] ^[extracted]
- Benchmarks predict downstream tasks "for only a narrow subset," so the evidence is "task-dependent rather than broad." [[references/sources/benchmark-predictive-validity]] ^[extracted]
- Seven LLMs scored 84–89% on synthetic class-level coding tasks and 25–34% on real-world classes. [[references/sources/synthetic-vs-real-code-benchmarks]] ^[extracted]
- Benchmarks differ in quality: BetterBench scored MMLU 5.5 and GPQA 11.0 on its weighted scale. [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] ^[extracted]

**Q3 Partial match and transfer.**

- GRADE rates evidence down "by one or even two levels" when it does not match the target question. The user of the evidence judges directness against the target. [[references/sources/grade-certainty-of-evidence]] ^[extracted]
- Cochrane allows not using evidence at all for a very different case, but warns against "rigidly applying the inclusion and exclusion criteria"; exclusion needs "compelling reasons." [[references/sources/grade-certainty-of-evidence]] ^[extracted]
- Test-criterion relations "vary substantially" across settings. Meta-analysis is the usual way to generalise them. [[references/sources/aera-testing-standards]] ^[extracted]
- Language, context completeness and domain each break transfer measurably. [[references/sources/multilingual-benchmark-transfer]], [[references/sources/gdpval]], [[references/sources/llm-capability-structure]] ^[extracted]
- Scores share a few latent capabilities, so related benchmarks carry information. That shared structure is measured over wide model populations; agreement among the top few models is often low. [[references/sources/llm-capability-structure]], [[references/sources/benchmark-agreement-testing]] ^[extracted]

**Q4 Combining evidence.**

- GRADE rates a body of evidence high to very low across five domains: risk of bias, inconsistency, indirectness, imprecision and publication bias. [[references/sources/grade-certainty-of-evidence]] ^[extracted]
- When group differences explain inconsistent results, GRADE reports separate estimates instead of pooling. [[references/sources/grade-certainty-of-evidence]] ^[extracted]
- A lead that is significant on a benchmark's own items can disappear for related items. [[references/sources/nist-ai-800-3]] ^[extracted]
- Weights are value judgments that need sensitivity analysis. [[references/sources/oecd-composite-indicators]] ^[extracted]
- Cochrane: certainty usually falls one level per factor, at most three in all. Wide intervals are "no evidence of an effect," not "evidence of no effect." [[references/sources/grade-certainty-of-evidence]] ^[extracted]
- HELM does not believe "there exists a universal aggregation" across scenarios and metrics. [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] ^[extracted]

**Q5 Existing routers.**

- RouteLLM validates on held-out public benchmarks. Under unified evaluation most routers "fail to reliably outperform a simple baseline." A tuned kNN over past outcomes matches complex routers. [[references/sources/llm-router-evaluation]] ^[extracted]
- On OpenRouter's router index, the best router ties the best single model. [[projects/bench-router/synthesis/openrouter-router-benchmarks]] ^[extracted]
- RouteLLM: "benchmark-dataset similarity" correlates with how well a router trained on that data performs on the benchmark. LLMRouterBench: routers often miss the one or few models that answer correctly ("model-recall failure"). [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] ^[extracted]

## Derived design

Each step cites the findings it rests on. `judgment` marks steps no source supports.

1. **One descriptor set for both sides.** Describe tasks and benchmark units on the same dimensions: activity (at several levels), content domain, language, context completeness, horizon in human time, and the measured outcome. Fill the benchmark side from its content specification (items, format, scoring), not from its category name. Use an intermediate activity level as the matching key, and keep difficulty apart from domain, tools and output. Sources: AERA content evidence, O*NET (DWA), ISCO-08, HELM, METR, GDPval.
2. **Classify the task at several levels and validate the classifier.** A language model may assign the levels, but its labels need an agreement check against human labels. Sources: Anthropic Economic Index, Bean et al.
3. **Grade directness per unit in ordinal steps.** Compare each dimension: match, partial or mismatch. A unit is direct when the activity, language and outcome match. Each mismatched dimension, or each step up the activity hierarchy, rates it down one level. Source: GRADE. The mapping of GRADE's population, intervention and outcome onto these dimensions, and the one-level-per-step rule, are `judgment`.
4. **Keep indirect evidence, labelled, instead of discarding it.** Use the most direct units first. Fall back to indirect units only when no direct ones exist, and say so. Exclude a unit only for a stated, compelling reason, such as a synthetic single-function benchmark for repository work. Treat cross-language evidence as indirect unless a native-language benchmark exists. Sources: GRADE, Cochrane §15.2.1, Rahman et al., MultiLoKo, Wu et al.
5. **Do not pool units of different directness.** Report comparisons per unit. When units disagree on the order of the candidates, explain the disagreement by a dimension, or rate the decision down for inconsistency. Sources: GRADE inconsistency, Perlitz et al., Ho et al.
6. **State the certainty of the decision.** Start from the best directness grade, then rate down one level per concern, at most three: imprecision (a gap inside the uncertainty of related items), inconsistency, risk of bias (benchmark quality, vendor-reported or contaminated results) and selective reporting. A gap inside the uncertainty is "insufficient evidence," not a tie. Sources: GRADE/Cochrane, NIST AI 800-3, NIST AI 800-2, BetterBench.
7. **Low certainty does not override the default.** When certainty is low or very low, keep the vendor-guided default or the best single profile. Sources: LLMRouterBench, OpenRouter router index. The threshold is `judgment`.
8. **Validate the mapping against outcomes.** Record each task's descriptors with its verified outcome. Per task class, check whether the benchmark-preferred choice predicted the outcome. Measure agreement among the actual candidate models, not a broad population. Test whether evidence-driven choices beat the default on held-out tasks. Sources: AERA validity generalization, METR trial, Gevers and Daelemans, Perlitz et al., RouteLLM.
9. **Use outcome similarity once data exists.** Nearest past tasks with known outcomes are a strong, simple routing signal and a check on the benchmark mapping. Sources: kNN routing, LLMRouterBench.

## Comparison with the current design

Update 2026-12-03: steps 3–6 were implemented as policy 8 (directness grades, labelled indirect evidence, per-unit `comparison_details`, reported certainty), with one-level task parents. A holdout calibration against draft labels keeps a `not_applicable` answer whose basis names a matched requirement as `one_step_indirect` (`eval/results/NOTES-relevance-calibration.md`). Steps 2 (human label check), 7 and 8–9 remain open. The list below describes the code before that change.

Code as of 2026-12-03:

- **Retrieval.** `bench_router/evidence.py:218-253` collects units whose facets overlap the task's facets. It drops units of a different task type and withholds generic units when specific ones exist. It orders the rest by how many facets match. This is a coarse directness order and agrees with step 4's "most direct first." ^[extracted]
- **Relevance.** `bench_router/decision.py:12,414-426` asks a decider for a 0–1 relevance score and accepts a unit only at 0.8 or above with a "directly measured" requirement. A rejected unit keeps its record in the output but counts as relevance 0. Step 3 replaces the score and cutoff with an ordinal grade. Step 4 keeps lower-graded units with a label. ^[extracted]
- **Vocabulary.** Facet values come largely from benchmark category names (for example LMArena categories) and have one level per axis. Steps 1–2 call for a task-side, multi-level description that benchmark units are mapped onto. ^[inferred]
- **Context and horizon.** `clarity` and `autonomy` exist as workload judgments for vendor guidance. They are not used to judge benchmark directness, which step 1 would add. ^[inferred]
- **Certainty and validation.** Comparisons are reported per unit without pooling, which matches step 5. There is no certainty statement (step 6). `feedback` outcomes are recorded but not used to validate the mapping (steps 8–9). ^[extracted]

## Contradictions & Open Questions

- Shared latent capabilities suggest evidence transfers widely. Benchmark agreement testing and domain reversals say it fails among top models. Both are true for different model populations; a router choosing among frontier models should follow the second. ^[inferred]
- No source maps GRADE's clinical dimensions onto software tasks, or says how many levels a given mismatch costs. These need calibration on labelled task–unit pairs. ^[inferred]
- No study measured how far a language gap affects coding-agent tasks whose instructions are non-English. ^[ambiguous]
- **Pooling.** The delegated run proposed random-effects pooling of benchmark scores per candidate, with a numeric variance penalty for indirectness. Cochrane chapter 10 describes the method, but it needs per-benchmark standard errors (rarely published by leaderboards) and comparable effect scales. GRADE gives separate estimates when groups differ, HELM rejects universal aggregation, and NIST AI 800-2 warns against arbitrary combination. This synthesis keeps per-unit comparisons; pooling is an option only for units of one construct with published errors. ^[inferred]
- **Hard exclusion.** The delegated run read Cochrane §15.2.1 as a hard cutoff. The next sentence on the page asks for "compelling reasons" instead of rigid criteria, so step 4 keeps exclusion as a reasoned exception. ^[extracted]
- **General factor.** A single-author preprint (Krakauer 2026) reports the shared variance of benchmark scores falling as labs specialised. It agrees with Ho et al.'s domain reversals but needs independent confirmation. [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] ^[ambiguous]
- Core GRADE 5 (BMJ 2025) and the updated GRADE Book chapter on indirectness were not read; only the older GRADE Handbook was.

## Sources Consulted

- [[references/sources/aera-testing-standards]]
- [[references/sources/grade-certainty-of-evidence]]
- [[references/sources/onet-content-model]]
- [[references/sources/anthropic-economic-index-tasks]]
- [[references/sources/gdpval]]
- [[references/sources/metr-developer-productivity-rct]]
- [[references/sources/benchmark-predictive-validity]]
- [[references/sources/nist-ai-800-3]]
- [[references/sources/benchmark-agreement-testing]]
- [[references/sources/llm-capability-structure]]
- [[references/sources/multilingual-benchmark-transfer]]
- [[references/sources/llm-router-evaluation]]
- [[references/sources/synthetic-vs-real-code-benchmarks]]
- [[_raw/_archived/2026-12-03-task-evidence-mapping-gemini-verified-excerpts]] — delegated-run passages that passed verification (O*NET DWA report, ISCO-08, BetterBench, Cochrane chapters 10, 14 and 15, HELM, RouteLLM, LLMRouterBench, Krakauer).
- Earlier pages reused: [[references/sources/helm]], [[references/sources/metr-time-horizon]], [[references/sources/oecd-composite-indicators]], [[projects/bench-router/synthesis/openrouter-router-benchmarks]]
- Concept page: [[concepts/task-evidence-mapping]]
- Rule-by-rule check of the current design: [[synthesis/Research: Authoritative Grounds for bench-router Design Rules]]
