---
title: "Task-to-benchmark evidence mapping: verbatim excerpts from testing, evidence-grading, occupational and LLM-evaluation sources"
fetched: 2026-12-03
scope: "Bounded verbatim excerpts, not full documents. Pages were downloaded with curl; PDF text was extracted locally with pypdf and HTML tags were stripped. Whitespace and PDF line-break hyphenation are normalised; wording is unchanged."
immutable: true
---

# AERA, APA and NCME, Standards for Educational and Psychological Testing (2014)

Source: <https://www.testingstandards.net/uploads/7/6/6/4/76643089/standards_2014edition.pdf> (open-access PDF published by AERA).

Part I, Validity: "Validity refers to the degree to which evidence and theory support the interpretations of test scores for proposed uses of tests." … "It is the interpretations of test scores for proposed uses that are evaluated, not the test itself."

Part I, Validity: evidence supporting a test's interpretation for placing students "does not permit inferring validity for other purposes (e.g., promotion or teacher evaluation)."

Evidence Based on Test Content: "Test content refers to the themes, wording, and format of the items, tasks, or questions on a test." … "Test developers often work from a specification of the content domain. The content specification carefully describes the content in detail, often with a classification of areas of content and types of items."

Evidence Based on Relations to Other Variables: "analyses of the relationship of test scores to variables external to the test provide another important source of validity evidence. External variables may include measures of some criteria that the test is expected to predict"

Validity generalization: "An important issue in educational and employment settings is the degree to which validity evidence based on test-criterion relations can be generalized to a new situation without further study of validity in that new situation. When a test is used to predict the same or similar criteria (e.g., performance of a given job) at different times or in different places, it is typically found that observed test-criterion correlations vary substantially." … "a variety of approaches to generalizing evidence from other settings has been developed, with meta-analysis the most widely used in the published literature."

# GRADE Working Group, GRADE Handbook (GRADEpro GDT) and Cochrane Handbook Chapter 14

Sources: <https://gdt.gradepro.org/app/handbook/handbook.html>; <https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-14> (Schünemann et al., last updated August 2023). The GRADE Handbook notes that Section 5.2 "has been updated in the new GRADE Book"; that update was not read.

GRADE Handbook, Table 5.1 (Quality of Evidence Grades): "High We are very confident that the true effect lies close to that of the estimate of the effect. Moderate We are moderately confident in the effect estimate: The true effect is likely to be close to the estimate of the effect, but there is a possibility that it is substantially different Low Our confidence in the effect estimate is limited: The true effect may be substantially different from the estimate of the effect."

GRADE Handbook §5.2.3 (Indirectness of evidence): "We are more confident in the results when we have direct evidence. Direct evidence consists of research that directly compares the interventions which we are interested in, delivered to the populations in which we are interested, and measures the outcomes important to patients. Authors of systematic reviews and guideline panels making recommendations should consider the extent to which they are uncertain about the applicability of the evidence to their relevant question and downgrade the quality rating by one or even two levels."

GRADE Handbook §5.2.3: "Directness is judged by the users of evidence tables, depending on the target population, intervention, and outcomes of interest."

GRADE Handbook §5.2.3, Example 4: "Whether to rate down quality by one or two levels due to indirectness in this context is a matter of judgment."

GRADE Handbook §5.2.2 (Inconsistency): "If inconsistency can be explained by differences in populations , interventions or outcomes , review authors should offer different estimates across patient groups, interventions, or outcomes."

Cochrane Handbook Chapter 14: "The GRADE approach specifies four levels of the certainty for a body of evidence for a given outcome: high, moderate, low and very low. GRADE assessments of certainty are determined through consideration of five domains: risk of bias, inconsistency, indirectness, imprecision and publication bias."

# US Department of Labor, O*NET Content Model

Source: <https://www.onetcenter.org/content.html>.

Work Activities: "Activities performed across a number of occupations. This hierarchy includes generalized, intermediate, and detailed work activities." The page lists "2,085 detailed work activities" and "24,087 DWA-task linkages".

# Handa et al. (Anthropic), "Which Economic Tasks are Performed with AI? Evidence from Millions of Claude Conversations" (arXiv 2503.04761v1, February 2025)

Source: <https://arxiv.org/html/2503.04761v1>.

Appendix B.1: the method has three steps, "a hierarchical taxonomy of the O*NET occupational tasks, 2) mapping from summarized, privacy-preserved, conversations to O*NET tasks with Clio, 3) connecting O*NET tasks to occupations." The O*NET database holds about 20K task descriptions (the HTML renders the number as LaTeX). "We constructed a multi-level taxonomy of tasks using Clio’s hierarchy generation step" … "This process recursively organizes base-level tasks into broader categories."

# Patwardhan et al. (OpenAI), "GDPval: Evaluating AI Model Performance on Real-World Economically Valuable Tasks" (arXiv 2510.04374v1, October 2025)

Source: <https://arxiv.org/html/2510.04374v1>.

§1: "the GDPval full set covers 1,320 tasks across 44 occupations, sourced to cover the majority of Work Activities tracked by O*NET for each occupation"

§5 Limitations: "The GDPval full set currently consists of only 44 occupations and 30 total tasks per occupation. It is therefore a limited, initial cut of knowledge work tasks, not a comprehensive evaluation of all possible occupational tasks."

§5 Limitations: "Tasks are precisely-specified and one-shot, not interactive: For GDPval, we provide the full context of the task in the prompt, but in real life it often takes effort to figure out the full context of a task and understand what to work on." … "the experiment in the “Under-contextualized GDPval” section ( section A.2.7 ) demonstrates how model performance degrades with less context."

# Becker et al. (METR), "Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity" (arXiv 2507.09089, July 2025)

Source: <https://arxiv.org/pdf/2507.09089>.

"recent AI systems slow down experienced open-source developers with moderate AI experience completing real issues on large, popular repositories they are highly familiar with. This observed slowdown serves as some evidence that AI capabilities in the wild may be lower than results on commonly used benchmarks may suggest."

# Gevers and Daelemans, "Benchmarking the Benchmarks: Testing the Predictive Validity of Commonsense Benchmarks" (arXiv 2608.03340, August 2026)

Source: <https://arxiv.org/abs/2608.03340> (abstract page).

Abstract: "Commonsense benchmarks show consistent cross-family predictive validity for only a narrow subset of downstream tasks, with smaller or metric-specific gains elsewhere. Overall, standardized commonsense benchmarks provide task-dependent rather than broad evidence of downstream commonsense competence."

# NIST AI 800-3, "Expanding the AI Evaluation Toolbox with Statistical Models" (2026)

Source: <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-3.pdf>.

Contributions: "We define two separate notions of accuracy: benchmark accuracy, or performance conditioned on a fixed benchmark; and generalized accuracy, performance on the superpopulation of related test items (Fig. 1)."

Figure caption: "Generalized accuracy CIs are larger than benchmark accuracy CIs because they account for the selection of benchmark items from a superpopulation. Notably, some pairs of LLMs may have significantly different benchmark accuracy but not generalized accuracy"

# Perlitz et al. (IBM Research), "Do These LLM Benchmarks Agree? Fixing Benchmark Evaluation with BenchBench" (arXiv 2407.13696v2, September 2024; NeurIPS 2025 as "Benchmark Agreement Testing Done Right")

Source: <https://arxiv.org/html/2407.13696v2>.

§1: "choosing a different subset of models produces substantially different correlation scores, leading to different conclusions about benchmark agreement. The figure demonstrates that two benchmarks can (and often do) show high agreement across a wide range of models, while agreement over a few top-ranked models remains low."

Figure 3 caption: "Agreement scores significantly vary across different appropriate reference benchmarks ."

# Burnell et al., "Revealing the structure of language model capabilities" (arXiv 2306.10062v1, 2023)

Source: <https://arxiv.org/html/2306.10062v1>.

Abstract: "We found evidence that LLM capabilities are not monolithic. Instead, they are better explained by three well-delineated factors that represent reasoning, comprehension and core language modeling. Moreover, we found that these three factors can explain a high proportion of the variance in model performance."

# Ruan, Maddison and Hashimoto, "Observational Scaling Laws and the Predictability of Language Model Performance" (arXiv 2405.10938)

Source: <https://arxiv.org/abs/2405.10938> (abstract page).

Abstract: "language model performance is a function of a low-dimensional capability space" … "we show that the agent performance of models such as GPT-4 can be precisely predicted from simpler non-agentic benchmarks"

# Ho et al. (Epoch AI and Google DeepMind), "A Rosetta Stone for AI Benchmarks" (arXiv 2512.00193v1)

Source: <https://arxiv.org/html/2512.00193v1>.

§4.3: "our model explicitly assumes that model capabilities can be described by a single number" … "In practice, model capabilities likely depend on a range of different skills, so that while Model A might be superior to Model B in one domain (e.g., coding), the ranking could be reversed in another domain (e.g., multimodal understanding)."

# Hupkes and Bogoychev (Meta), "MultiLoKo: a multilingual local knowledge benchmark for LLMs spanning 31 languages" (arXiv 2504.10356v2)

Source: <https://arxiv.org/html/2504.10356v2>.

Abstract: "we find a substantial effect of the question language, indicating suboptimal knowledge transfer between languages . Lastly, we find that using local vs English-translated data can result in differences more than 20 points for the best performing models, drastically change the estimated difficulty of some languages ."

# Wu et al., "The Bitter Lesson Learned from 2,000+ Multilingual Benchmarks" (arXiv 2504.15521v1)

Source: <https://arxiv.org/html/2504.15521v1>.

Abstract: "translating English benchmarks into other languages proves insufficient, as localized benchmarks demonstrate significantly higher alignment with local human judgments (0.68) than their translated counterparts (0.47)."

# Ong et al., "RouteLLM: Learning to Route LLMs with Preference Data" (arXiv 2406.18665v4; ICLR 2025)

Source: <https://arxiv.org/html/2406.18665v4>.

§2: "Hybrid-LLM evaluates on the MixInstruct test split and lacks evidence of out-of-domain generalization, whereas we aim to demonstrate this by evaluating on several decontaminated public benchmarks."

# Li et al. (Northwestern Polytechnical University and others), "LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing" (arXiv 2601.07206v1, January 2026)

Source: <https://arxiv.org/html/2601.07206>.

Conclusions: "Under a unified evaluation, most routing methods collapse to similar performance, and multiple recent approaches, including widely deployed commercial routers, fail to reliably outperform a simple baseline. A large and persistent gap to the Oracle remains, driven primarily by systematic model-recall failures rather than insufficient ensemble capacity."

# Li, "Rethinking Predictive Modeling for LLM Routing: When Simple kNN Beats Complex Learned Routers" (arXiv 2505.12601v1)

Source: <https://arxiv.org/html/2505.12601v1>.

§1: "when carefully implemented and tuned, a simple kNN-based router consistently matches or outperforms a wide range of complex learned approaches across diverse routing scenarios."

# Not captured

- Core GRADE 5 (Guyatt et al., BMJ 2025;389:e083865): PubMed returned HTTP 203 with no body; only search-result summaries were seen.
- The updated GRADE Book section on indirectness (book.gradepro.org) was not read.
- ILO ISCO-08 and ESCO were not read.
