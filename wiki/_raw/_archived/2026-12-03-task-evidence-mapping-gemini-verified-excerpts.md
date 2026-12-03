---
title: "Task-to-benchmark evidence mapping: passages found by a delegated Gemini run, verified against the live pages"
fetched: 2026-12-03
scope: "Bounded verbatim excerpts. A bench-router run (gemini-4-hydrogen, high effort; run 2af3feef-3b8c-42d3-bea1-12e953047592) proposed them. Each passage was re-downloaded with curl and string-matched against the page text (PDF via pypdf). All 21 passages in the run were found; four differ only in spacing around citation brackets or symbols. Only passages the wiki uses are kept, and some are extended with the surrounding sentence read on the page."
immutable: true
---

# National Center for O*NET Development, Summary Report: Updating the Detailed Work Activities (2003)

Source: <https://www.onetcenter.org/dl_files/DWA_summary.pdf>.

"Work Activities as listed in the O*NET Content Model are good descriptors of work; however, since they are broad descriptors of work they are less viable for differentiating nuances within an occupation" … "Tasks while providing high differentiation are occupation specific and provide little opportunity for cross-occupation comparisons. Detailed Work Activities are an intermediate descriptor that allows cross-occupational matching while preserving differentiation, provide a common language for work description, and are easy to understand."

# ILO, Revision of ISCO-08 (UN Committee of Experts on International Statistical Classifications, 2022, Session 7)

Source: <https://unstats.un.org/unsd/classifications/Meetings/UNCEISC2022/UNCEISC_2022_meeting_Session_7b3_ISCO-08_Revision.pdf>.

"Skill specialization Considered in terms of four concepts: ➢ the field of knowledge required ➢ the tools and machinery used ➢ the materials worked on or with ➢ the kinds of goods and services produced ➢ Occupations are grouped on the basis of their similarity in terms of the skill level and skill specialization required for the jobs"

# Rahman, Khatoonabadi and Shihab, "Beyond Synthetic Benchmarks: Evaluating LLM Performance on Real-World Class-Level Python Code Generation" (arXiv 2510.26130v3)

Source: <https://arxiv.org/html/2510.26130v3>.

Abstract: "Our systematic evaluation across seven state-of-the-art LLMs reveals fundamental limitations masked by synthetic benchmarks: while LLMs achieve 84–89% correctness on synthetic tasks, they attain only 25–34% on real-world classes, with minimal distinction between seen and unseen codebases."

# Reuel et al., BetterBench (arXiv 2411.12990v1), §7

Source: <https://arxiv.org/html/2411.12990v1>.

"Not all benchmarks are of the same quality. Model developers frequently report performance on benchmarks that vary significantly in quality. For instance, the widely-used MMLU benchmark scored the lowest in our assessment (weighted average: 5.5), while GPQA scored significantly higher (weighted average: 11.0)."

# Cochrane Handbook for Systematic Reviews of Interventions

Chapter 14 (<https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-14>), §14.2.2: "Second, a review may find randomized trials that meet eligibility criteria but address a restricted version of the main review question in terms of population, intervention, comparator or outcomes."

Chapter 14, §14.2.1: "Usually, certainty rating will fall by one level for each factor, up to a maximum of three levels for all factors. If there are very severe problems for any one domain" … "evidence may fall by two levels due to that factor alone. It is not possible to rate lower than ‘very low certainty’ evidence."

Chapter 15 (<https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-15>), §15.2.1: "Another decision users must make is whether their individual case or population of interest is so different from those included in the studies that they cannot use the results of the systematic review and meta-analysis at all. Rather than rigidly applying the inclusion and exclusion criteria of studies, it is better to ask whether or not there are compelling reasons why the evidence should not be applied to a particular patient."

Chapter 15, §15.6.4: "A common mistake is to confuse ‘no evidence of an effect’ with ‘evidence of no effect’. When the confidence intervals are too wide (e.g. including no effect), it is wrong to claim that the experimental intervention has ‘no effect’ or is ‘no different’ from the comparator intervention."

Chapter 10 (<https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-10>), §10.10.4: "To undertake a random-effects meta-analysis, the standard errors of the study-specific estimates (SE i in Section 10.3.1 ) are adjusted to incorporate a measure of the extent of variation, or heterogeneity, among the intervention effects observed in different studies"

# Liang et al., HELM (arXiv 2211.09110v2), §11.3

Source: <https://arxiv.org/html/2211.09110v2>.

"We leave the question of aggregating model performance to a single number (or a single number per scenario, or per metric) to future work. We do not believe there exists a universal aggregation that satisfies all preferences, reflects all values, or captures all circumstances appropriately."

# Ong et al., RouteLLM (arXiv 2406.18665), §5.3

Source: <https://arxiv.org/pdf/2406.18665>.

"A higher benchmark-dataset similarity score is correlated with stronger performance on that benchmark for routers trained using the corresponding dataset, as shown in Section 5.1."

# Li et al., LLMRouterBench (arXiv 2601.07206v1), §4.2.1

Source: <https://arxiv.org/html/2601.07206v1>.

"A key contributor is model-recall failure: when only one or a few candidate models produce the correct answer, current routers often fail to select them."

# Krakauer (Santa Fe Institute), "The Rise and Fall of G in AGI" (arXiv 2604.09911v1), §5.2

Source: <https://arxiv.org/html/2604.09911v1>. Single-author preprint.

"The fall (to 77%) reflects architectural divergence as labs began to specialize: mixture-of-experts architectures, inference-time reasoning chains, tool augmentation, and code-specialized fine-tuning."

# Not kept

- ESCO "What is ESCO" and the NAGB slide on AERA validity sources: verbatim, but the primary sources (AERA Standards, O*NET) are already captured.
- NIST AI 800-3 news release and NIST AI 100-1 §3.1: verbatim; NIST AI 800-3 itself is captured in the session's own excerpts.
- Ye et al. psychometrics review (arXiv 2505.08245v3) on cross-lingual inconsistency: it concerns psychological-trait measurement, not task performance.
- GraphRouter (arXiv 2410.03834v2): verbatim, describes architecture only.
