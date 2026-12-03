---
title: >-
  Task-to-benchmark evidence mapping: validity, directness and certainty
category: concepts
tags: [evaluation-methodology, validity, routing, taxonomy]
sources:
  - "url:https://www.testingstandards.net/uploads/7/6/6/4/76643089/standards_2014edition.pdf"
  - "url:https://gdt.gradepro.org/app/handbook/handbook.html"
  - "url:https://www.onetcenter.org/content.html"
  - "url:https://doi.org/10.6028/NIST.AI.800-3"
  - "url:https://arxiv.org/html/2407.13696v2"
  - "url:https://arxiv.org/html/2601.07206"
created: 2026-12-03T02:30:00Z
updated: 2026-12-03T02:30:00Z
as_of: 2026-12-03
summary: >-
  How published testing, evidence-grading and LLM-evaluation methodology treat the question "which test results count as evidence for this task, and how much".
provenance:
  extracted: 0.5
  inferred: 0.5
  ambiguous: 0.0
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-03
tier: supporting
---

# Task-to-benchmark evidence mapping: validity, directness and certainty

A router that uses public benchmarks must decide which results speak to a delegated task. No AI-evaluation source answers this for routers directly. Three older fields do answer the same question in their own settings: psychological testing (when a score supports a use), evidence-based medicine (how much a study counts for a question it did not ask), and occupational statistics (how to describe work so that descriptions can be compared).

## Validity belongs to a use, not to a benchmark

The testing standards define validity as support for "the interpretations of test scores for proposed uses," and say evidence for one use "does not permit inferring validity for other purposes." A benchmark is therefore not relevant in general. It is relevant to a stated task class, and only as far as evidence supports that link. See [[references/sources/aera-testing-standards]]. ^[extracted]

Two kinds of evidence apply. Content evidence compares a test's items with a content specification. Criterion evidence relates scores to the outcomes the test should predict. AI-evaluation studies show why the second matters: METR's randomized trial found AI capabilities "in the wild may be lower" than benchmarks suggest, and commonsense benchmarks predict downstream tasks "for only a narrow subset." See [[references/sources/metr-developer-productivity-rct]] and [[references/sources/benchmark-predictive-validity]]. ^[extracted]

## Directness is judged per dimension and graded in steps

GRADE calls evidence direct when it studies the population, intervention and outcomes of interest. When it does not, reviewers rate certainty down "by one or even two levels," and the user of the evidence judges directness "depending on the target." The result is an ordinal grade, not a similarity score. See [[references/sources/grade-certainty-of-evidence]]. ^[extracted]

For routing, the GRADE elements map onto task dimensions: the kind of work and its domain (population), the language and context given (setting), and the measured result (outcome). This mapping is a design choice; no source supplies it. ^[inferred]

Some dimensions are known to break transfer:

- **Language.** Question language has "a substantial effect," and translated benchmarks track local judgments worse than native ones. See [[references/sources/multilingual-benchmark-transfer]]. ^[extracted]
- **Context completeness.** GDPval shows performance "degrades with less context" than its fully specified tasks give. See [[references/sources/gdpval]]. ^[extracted]
- **Domain.** Rankings "could be reversed" between domains such as coding and multimodal work. See [[references/sources/llm-capability-structure]]. ^[extracted]

## Describing tasks at several levels

O*NET describes work in a hierarchy of generalized, intermediate and detailed activities. Anthropic mapped millions of conversations onto O*NET tasks through a multi-level taxonomy and validated the mapping against human labels. A task can therefore be placed at several levels, and evidence can be sought at the most specific level that has any. See [[references/sources/onet-content-model]] and [[references/sources/anthropic-economic-index-tasks]]. ^[extracted]

## Certainty of the combined judgment

GRADE rates a body of evidence high, moderate, low or very low across five domains: risk of bias, inconsistency, indirectness, imprecision and publication bias. When differences between groups explain inconsistent results, it gives separate estimates instead of one pooled number. ^[extracted]

The LLM-specific counterparts:

- **Imprecision.** NIST AI 800-3 shows that a lead significant on a benchmark's own items can vanish for related items. See [[references/sources/nist-ai-800-3]]. ^[extracted]
- **Inconsistency among top models.** Benchmarks that agree over many models can disagree over the top few. See [[references/sources/benchmark-agreement-testing]]. ^[extracted]

## The baseline to beat

Under a unified evaluation, most published routers "fail to reliably outperform a simple baseline," and a tuned kNN router over past outcomes matches complex ones. Any mapping must show that its choices beat the best single model on held-out tasks. See [[references/sources/llm-router-evaluation]] and [[projects/bench-router/synthesis/openrouter-router-benchmarks]]. ^[extracted]

## Related

- [[synthesis/Research: Task-to-Benchmark Evidence Mapping]]
- [[concepts/evaluation-comparability-and-uncertainty]]
- [[concepts/routing-design-provenance]]
