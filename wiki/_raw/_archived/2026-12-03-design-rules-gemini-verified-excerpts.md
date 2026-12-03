---
title: "Design-rule authorities found by a delegated Gemini run, verified against the live pages"
fetched: 2026-12-03
scope: "Bounded verbatim excerpts. A bench-router run (gemini-4-hydrogen, high effort; run a43ace94-74a6-47bd-af96-4b39bc758f55) proposed them. Each passage was then re-downloaded with curl and string-matched against the page text (PDF via pypdf). 'exact' means the normalised passage occurs verbatim; 'markup' means the words match and only spacing around citation brackets differs. Only passages used by the wiki are kept here."
immutable: true
---

# Unicode Consortium, UAX #24 Unicode Script Property (Revision 41)

Source: <https://www.unicode.org/reports/tr24/> (exact).

§1: "For example, the Russian language is written with a distinctive set of letters, as well as other marks or symbols that together form a subset of the Cyrillic script. Other languages using the Cyrillic script, such as Ukrainian or Serbian, employ a different subset of those letters."

§1.3: "As a result, using the block names as simplistic substitute for script identity generally leads to poor results."

# W3C Internationalization, "Choosing a Language Tag"

Source: <https://www.w3.org/International/questions/qa-choosing-language-tags> (exact).

"Script subtags should only be used as part of a language tag when the script adds some useful distinguishing information to the tag. Usually this is because a language is written in more than one script or because the content has been transcribed into a script that is unusual to the language"

# ISO/IEC Directives, Part 2

Source: <https://www.iso.org/sites/directives/current/part2/index.xhtml>. The run cited Clause 8.4 for the second passage; on the page it sits in Clause 5, just before 5.8.

(exact) "These types of provision are distinguished by the form of wording they employ; e.g. instructions are expressed in the imperative mood, recommendations by the use of the auxiliary “should” and requirements by the use of the auxiliary “shall”."

(markup) "If it is considered necessary to repeat a requirement from an exterior source, its source shall be referenced precisely (see 10.1)."

# OECD Framework for the Classification of AI Systems (2022, two-page summary)

Source: <https://wp.oecd.ai/app/uploads/2022/02/Classification-2-pager-1.pdf> (exact).

"The framework classifies AI systems and applications along the following dimensions: People & Planet, Economic Context, Data & Input, AI Model and Task & Output."

"How autonomous are the system’s actions and what role do humans play?"

# Reuel et al., BetterBench (arXiv 2411.12990v1)

Source: <https://arxiv.org/html/2411.12990v1>.

(exact) "We do not consider third-party information that was not released by the benchmark developers themselves."

(exact) "As benchmarks are primarily used to compare models, users must know the intra-model variance of a benchmark to determine whether observed inter-model variances are genuine performance differences or arise from noisy results."

(markup) "Versioning. Minor updates (e.g., removing faulty prompts) should be clearly indicated via task versioning [13]. Major updates require releasing new benchmark versions, as exemplified by the AgentBench v0.1 and v0.2 releases [52]."

# NIST AI 600-1, Generative AI Profile (2024)

Source: <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> (exact).

"GAI value chains involve many third-party components such as procured datasets, pre-trained models, and software libraries. These components might be improperly obtained or not properly vetted, leading to diminished transparency or accountability for downstream users."

# NIST AI 100-1, AI Risk Management Framework 1.0 (2023)

Source: <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf> (exact).

"In addition, measurement approaches can be oversimplified, gamed, lack critical nuance, become relied upon in unexpected ways, or fail to account for differences in affected groups and contexts."

# European Commission JRC (CC-COIN), 10-Step Guide, Step 6: Weighting

Source: <https://knowledge-for-policy.ec.europa.eu/composite-indicators/toolkit_en/navigation-page/10-step-guide_en/step-6-weighting_en> (exact).

"Weights usually have an important impact on the composite indicator value and on the resulting ranking, especially whenever higher weight is assigned to indicators on which some countries excel or fail. This is why weighting models need to be made explicit and transparent."

# Not kept

The run's Perlitz et al. (arXiv 2308.11696) passage on aggregation, its Chatbot Arena win-rate passage and its RFC 2119 reading were verbatim. They are not kept because the run's reading stretched them beyond what they say; see the synthesis page.
