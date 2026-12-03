---
title: "Authoritative guidance for bench-router's self-designed rules: verbatim excerpts"
fetched: 2026-12-03
scope: "Bounded verbatim excerpts from eleven publications, not full documents. PDF passages were extracted locally with pypdf; HTML passages were read through a fetch tool. Line breaks and hyphenation from PDF extraction are normalised; wording is unchanged."
immutable: true
---

# NIST AI 800-2 ipd (CAISI, January 2026, Initial Public Draft)

Source: <https://doi.org/10.6028/NIST.AI.800-2.ipd> (PDF, 39 pages). Title: "Practices for Automated Benchmark Evaluations of Language Models".

Practice 1.2, item 2: "Is what the benchmark measures relevant to the evaluation objective? Document the relationship between the benchmark and evaluation objective."

Practice 1.2, item 2.a.i: "Test items should have high coverage across the entire space of tasks that pertain to the evaluation objectives and few items should be irrelevant. It may be possible to filter an existing benchmark to use only the subset of test items that are relevant to the evaluation objectives."

Practice 1.2, item 2.b: "existing benchmarks may instead measure proxy tasks which are prerequisites, subparts, or close relations to the task of interest."

Practice 1.2, item 3.a: "If the objective is to compare model performance during development, then a benchmark that is either too hard or too easy to the point of saturating is not useful."

Practice 1.2, item 4.c: "If systems are trained to solve specific benchmark contents or formats, evaluation results may become “contaminated” — systems may take advantage of spurious relationships in the benchmark data to score higher than they would on unseen data in practice."

Practice 2.1, design principle 1: "Comparability. If the evaluation objective is to compare models or systems, the evaluation protocol should be designed such that evaluation results can be meaningfully compared. As a rule of thumb, the greater the consistency of a protocol between different models or systems, the more comparable results will be."

Practice 2.1, design principle 2: "to design for real-world validity, models can be scaffolded in ways that mirror the scaffolding that they would be used with in real-world applications. Similarly, cost-performance tradeoff settings (e.g., reasoning effort) can be chosen to mirror real-world usage."

Practice 2.1, design principle 3: "to meaningfully compare evaluation results on a one-dimensional measurement scale, execution costs should be controlled to be uniform across systems." … "if one is willing to report both costs and performance alongside each other, then comparability is valid even if different systems incur different costs."

Practice 2.2: "Semantic Versioning can be a helpful format to use, as it allows an evaluator to mark breaking changes (e.g., as major version increments), points at which the results of an evaluation before and after a change are no longer properly comparable."

Practice 3.1, item 1: "the Bradley-Terry model’s assumption that model rankings are transitive results in much smaller confidence intervals for model performance. Any assumptions used in results analysis including the application of statistical modeling should be clearly specified and reported"

Practice 3.1, item 2: "If evidence suggests that the benchmark measures multiple constructs, then care should be taken that aggregate metrics do not combine these measurements in an arbitrary manner."

Practice 3.1, item 3: "Whenever possible, statistics are reported with estimated uncertainties for associated sources of variation [15]. Uncertainty quantifications could take the form of standard errors, confidence intervals, credible intervals, etc. as appropriate and should be clearly defined."

Practice 3.1, item 5: "Comparisons are supported by appropriate statistical tests. For example, a comparison can be made between mean scores of two evaluated models using a statistical test on the paired difference with appropriate standard error. However, statistical test results should be interpreted probabilistically and considered alongside effect size."

# OECD/JRC, Handbook on Constructing Composite Indicators: Methodology and User Guide (2008)

Source: <https://knowledge-for-policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf> (ISBN 978-92-64-04345-9, © OECD 2008).

Step 6 (Weighting and aggregation): "Regardless of which method is used, weights are essentially value judgements."

Step 6 (Weighting and aggregation): "Most composite indicators rely on equal weighting (EW) … it could also disguise the absence of a statistical or an empirical basis, e.g. when there is insufficient knowledge of causal relationships or a lack of consensus on the alternative."

Part 2, §6 (weighting methods): "This implies compensability among indicators, i.e. the possibility of offsetting a deficit in some dimension with an outstanding performance in another. This is an important feature of this method, and should be carefully evaluated vis-à-vis the objectives of the overall analysis."

Step 7 (Uncertainty and sensitivity analysis): "Composite indicator development involves stages where subjective judgements have to be made: the selection of individual indicators, the treatment of missing values, the choice of aggregation model, the weights of the indicators, etc."

# ODNI, Intelligence Community Directive 203, Analytic Standards (signed 2 January 2015, as amended)

Source: <https://archive.dni.gov/files/documents/ICD/ICD-203.pdf>.

D.6.e(1): "Properly describes quality and credibility of underlying sources, data, and methodologies: Analytic products should identify underlying sources and methodologies upon which judgments are based … Such factors can include accuracy and completeness, possible denial and deception, age and continued currency of information"

D.6.e(3): "Properly distinguishes between underlying intelligence information and analysts' assumptions and judgments: Analytic products should clearly distinguish statements that convey underlying intelligence information used in analysis from statements that convey assumptions or judgments."

# Anthropic, "A statistical approach to model evaluations" (19 November 2024)

Source: <https://www.anthropic.com/research/statistical-approach-to-model-evals> (paper: arXiv 2411.00640).

Recommendation 1: "we encourage researchers to report the SEM, derived from the Central Limit Theorem, alongside each calculated eval score"

Recommendation 2: "we recommend clustering standard errors on the unit of randomization (for example, passage of text)" … "clustered standard errors on popular evals can be over three times as large as naive standard errors"

Recommendation 4: "Eval scores don't have any meaning on their own; they only make sense in relation to one another" … "our paper recommends reporting pairwise information" … "whenever two or more models are being compared."

# Chiang et al., "Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference" (arXiv 2403.04132, ICML 2024)

Source: <https://arxiv.org/abs/2403.04132>.

§4: "previous evolutions of our online interface have reported different ranking scores, such as the Elo score" … "We made this change because the BT coefficients are better for the purpose of statistical estimation."

§5: "we report an approximate ranking for each model that accounts for the uncertainty in the estimation of the score."

# Liang et al., "Holistic Evaluation of Language Models" (HELM, TMLR 08/2023)

Source: <https://arxiv.org/abs/2211.09110>.

§1, principle 3: "Standardization. Our object of evaluation is the language model, not a scenario-specific system. Therefore, in order to meaningfully compare different LMs, the strategy for adapting an LM to a scenario should be controlled for. Furthermore, each LM should be evaluated on the same scenarios to the extent possible."

§3.1: "We taxonomize scenarios as shown in Figure 8 based on (i) a task (e.g. question answering, summarization), which characterizes what we want a system to do; (ii) a domain (e.g. a Wikipedia 2018 dump)"

§3.1, Domains: "Domains are a familiar construct in NLP, yet their imprecision complicates systematic coverage of domains. We further decompose domains according to 3 W’s: 1. What (genre) … 2. When (time period) … 3. Who (demographic group)"

# Reuel et al., "BetterBench" (NeurIPS 2024 Datasets and Benchmarks)

Source: <https://arxiv.org/abs/2411.12990>.

Abstract: most benchmarks "do not report statistical significance of their results nor allow for their results to be easily replicated."

§4.3: "reporting the statistical significance of results is necessary so that users can understand a benchmark's actual signal"

§4.4: "An optimally designed, implemented, and documented benchmark will cease to be useful if it is not maintained." … "authors should include a corresponding statement indicating that the benchmark was retired"

Figure 1 (retirement stage): "Communicate retirement plan" … "mark benchmark as 'retired'"

# Bean et al., "Measuring what Matters: Construct Validity in Large Language Model Benchmarks" (NeurIPS 2025 Datasets and Benchmarks)

Source: <https://arxiv.org/abs/2511.04703>.

§5.1 checklist: "Provide a precise and operational definition for the phenomenon being measured" / "Specify the scope of the phenomenon being covered and acknowledge any excluded aspects" / "Identify if the phenomenon has sub-components and ensure they are measured separately"

§5.2 checklist: "Validate any automated output parsing techniques for accuracy, consistency and bias"

§5.3: "Benchmarks use finite sets of task items as proxies for complex phenomena. Each item can be seen as drawn from a larger possible set, so sampling should be representative of the task space."

§5.8 checklist: "Justify the relevance of the benchmark for the phenomenon with real-world applications"

# METR, "Measuring AI Ability to Complete Long Software Tasks" (arXiv 2503.14499; blog 19 March 2025)

Source: <https://arxiv.org/abs/2503.14499>, <https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/>.

Abstract: "This is the time humans typically take to complete tasks that AI models can complete with 50% success rate."

Blog: "depends on methodological choices like the tasks used and the humans whose performance is measured"

# Unicode Consortium: UAX #24 (Revision 41, Unicode 18.0.0, 2026-08-28) and Basic FAQ

Sources: <https://www.unicode.org/reports/tr24/>, <https://www.unicode.org/faq/basic_q.html>.

UAX #24 §1: "The writing system for a language occasionally employs more than one script." … "The best known example is the Japanese language, whose writing system uses four scripts"

UAX #24 §2.1: "The implicit values Common or Inherited do not indicate which scripts a character is used with"

FAQ, "Does Unicode encode scripts or languages?": "The Unicode Standard encodes scripts used for writing languages, rather than languages." … "despite the fact that the Latin script is used for the alphabets of thousands of different languages"

FAQ, "How many languages are covered by Unicode?": "Many languages are written in multiple scripts."

# IETF: BCP 47 (RFC 5646, September 2009) and BCP 14 (RFC 2119, March 1997; RFC 8174, May 2017)

Sources: <https://www.rfc-editor.org/rfc/rfc5646>, <https://www.rfc-editor.org/rfc/rfc2119>, <https://www.rfc-editor.org/rfc/rfc8174>.

RFC 5646 §2.2.3: "Script subtags are used to indicate the script or writing system variations" … "the script subtag SHOULD be omitted when it adds no distinguishing value to the tag" … example "sr-Latn" (Serbian written using the Latin script).

RFC 2119 §1: MUST "mean that the definition is an absolute requirement". §3: SHOULD "mean that there may exist valid reasons in particular circumstances to ignore a particular item". §5: MAY "mean that an item is truly optional."

RFC 8174 §2: "These words have the meanings specified herein only when they are in all capitals." … "When these words are not capitalized, they have their normal English meanings and are not affected by this document."

# Not captured

- ISO/IEC Directives Part 2 (verbal forms): the official page returned HTTP 403.
- NATO AJP-2.1 / Admiralty grading: no official copy was read; only a secondary encyclopedia article.
- NIST AI 800-3 (statistical models for AI evaluations): not listed on the CAISI guidelines page on 2026-12-03 and not read.
