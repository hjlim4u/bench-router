---
title: >-
  OpenAI model and reasoning-effort selection
category: references
tags: [source, agentic, reasoning]
sources:
  - "url:https://developers.openai.com/api/docs/guides/model-selection"
  - "url:https://developers.openai.com/codex/models"
created: 2026-10-19T01:52:29Z
updated: 2026-12-17T06:30:00Z
as_of: 2026-12-17
summary: >-
  Official OpenAI model roles, numbered starting combinations, and per-task recommendation tables as of 2026-12-17 (GPT-6.3 Astra replaces GPT-6.2 Astra), plus Codex effort, context, Max/Ultra and Persistent guidance and dated earlier captures.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.45
lifecycle: draft
lifecycle_changed: 2026-10-19
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-10-19-openai-model-selection|2026-10-19-openai-model-selection]]"
  - "[[_raw/_archived/2026-10-24-openai-model-selection|2026-10-24-openai-model-selection]]"
  - "[[_raw/_archived/2026-10-27-openai-model-selection|2026-10-27-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-13-openai-model-selection|2026-11-13-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-18-openai-model-selection|2026-11-18-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-26-openai-model-selection|2026-11-26-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-26-openai-codex-models|2026-11-26-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-04-openai-codex-models|2026-12-04-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-17-openai-model-selection|2026-12-17-openai-model-selection]]"
  - "[[_raw/_archived/2026-12-17-openai-codex-models|2026-12-17-openai-codex-models]]"
---

# OpenAI model and reasoning-effort selection

OpenAI's Model selection guide (`developers.openai.com/api/docs/guides/model-selection.md`) and Codex models page (`developers.openai.com/codex/models.md`), checked on 2026-12-17. Quotations are verbatim from the 2026-12-17 captures unless a section says otherwise. Since the GPT-6.3 Astra release (2026-12-11), **GPT-6.3 Astra** is the Astra model in both pages; **GPT-6.2 Astra** is no longer in the model-selection guide and appears in Codex only under "Additional models". ^[extracted]

## Current guidance — checked 2026-12-17

### Meet the models

New section on the model-selection page. Verbatim:

| Model | Label | Examples |
|---|---|---|
| GPT-6.3 Astra | Coding, design, and research | Extend an existing app, turn a sketch into a 3D model, or test a study’s assumptions with code. |
| GPT-6.2 Sol | Efficient everyday work | Write and test code, draft clear documents, and complete multistep workflows across apps. |
| GPT-6.1 Terra | Visual reasoning and computer use | Navigate desktop apps, write concise summaries, and fix narrowly scoped bugs. |
| GPT-6 Luna | Frequent, bounded tasks | Edit existing files, extract fields, and triage routine requests. |

### How to think about models and reasoning effort

> - For most API workflows, start with **GPT-6.2 Sol** at medium reasoning effort.
> - Choose **GPT-6.3 Astra** to trace a bug across services, build an interface from a mockup, or test a research hypothesis with code.
> - Use **GPT-6 Luna** for small, repeatable tasks.
> - Choose **GPT-6.1 Terra** to interpret visual information, such as charts and screenshots.

> For tasks that need many rounds of testing, use persistent reasoning in the Responses API instead of setting a fixed reasoning effort. This gives GPT-6.3 Astra up to 24 hours to work.

(Link target removed from the second quote; wording unchanged.) Only the Astra bullet and the persistent-reasoning paragraph are new; on 2026-11-26 the Astra bullet read "Choose **GPT-6.2 Astra** for demanding engineering or analysis." ^[extracted]

### Documented starting points

| Model | Effort shown in the guide | Workload, verbatim |
|---|---|---|
| GPT-6 Luna | Low | Making small edits to files and extracting fields when the expected result is clear. |
| GPT-6 Luna | Extra high | Finding updates across apps, prioritizing follow-ups, and solving problems with clear constraints. |
| GPT-6.1 Terra | Medium | Navigating desktop apps, updating records, and making focused fixes you can verify. |
| GPT-6.2 Sol | Medium | Fixing bugs and adding features in an existing codebase, or drafting documents for review. |
| GPT-6.2 Sol | Extra high | Working through multistep tasks that need testing and revision along the way. |
| GPT-6.3 Astra | Low | Turning a clear brief into polished work that follows your existing style and conventions. |
| GPT-6.3 Astra | Medium | Revising an app to match a mockup while keeping its existing features working. |
| GPT-6.3 Astra | Extra high | Comparing conflicting studies and testing which assumptions could change your decision. |

The Luna, Terra and Sol rows are unchanged since the 2026-11-26 capture. The three Astra rows changed model and text; the GPT-6.2 Astra texts of 2026-11-26 were "Turning a clear brief into polished work that's ready to use." (Low), "Planning and carrying out complex projects, adjusting the approach as new information comes in." (Medium), and "Solving open-ended problems that require weighing trade-offs and testing assumptions." (Extra high). ^[extracted]

### Model strengths

> Ratings are estimates drawn on benchmarks and task reviews.

All six work types order the models `GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna`. "(estimate)" follows every model in 3D and design, and follows GPT-6.3 Astra in Creating deliverables and Computer use. Software engineering, Data analysis and Research decisions carry no estimate label. ^[extracted]

### Find the right model for your workflow

New on the page: per-task tables with three priorities, "Lower latency & costs", "Balanced" and "Higher quality outputs". The page prints them as Markdown tables; earlier captures only had the interactive widget (`docs/evidence/2026-10-26-source-audit/openai-interactive.json`). Two tables verbatim: ^[extracted]

**Software engineering**

| Task | Lower latency & costs | Balanced | Higher quality outputs |
| --- | --- | --- | --- |
| Fix a well-scoped bug | GPT-6 Luna · Low | GPT-6.1 Terra · Low | GPT-6.2 Sol · Low |
| Update or debug existing software | GPT-6.1 Terra · Medium | GPT-6.2 Sol · Medium | GPT-6.3 Astra · Extra high |
| Build application features | GPT-6.2 Sol · Low | GPT-6.2 Sol · Medium | GPT-6.3 Astra · Extra high |
| Migrate an app or service | GPT-6.2 Sol · Medium | GPT-6.2 Sol · High | GPT-6.3 Astra · Extra high |
| Build polished applications | GPT-6.2 Sol · Medium | GPT-6.3 Astra · Medium | GPT-6.3 Astra · Extra high |
| Other | GPT-6.2 Sol · Low | GPT-6.2 Sol · Medium | GPT-6.3 Astra · Extra high |

**Creating deliverables**

| Task | Lower latency & costs | Balanced | Higher quality outputs |
| --- | --- | --- | --- |
| Make small edits to existing files | GPT-6 Luna · Low | GPT-6 Luna · Medium | GPT-6 Luna · High |
| Create slides or spreadsheets | GPT-6 Luna · High | GPT-6.2 Sol · High | GPT-6.3 Astra · High |
| Adapt existing content | GPT-6.1 Terra · Medium | GPT-6.2 Sol · Medium | GPT-6.2 Sol · High |
| Create a coordinated set of files from input data | GPT-6.1 Terra · High | GPT-6.2 Sol · High | GPT-6.3 Astra · High |
| Turn source material into a final output | GPT-6.2 Sol · Medium | GPT-6.2 Sol · High | GPT-6.3 Astra · High |
| Create a high-quality, complex deliverable | GPT-6.2 Sol · High | GPT-6.3 Astra · High | GPT-6.3 Astra · Extra high |
| Other | GPT-6.1 Terra · Medium | GPT-6.2 Sol · Medium | GPT-6.3 Astra · Medium |

> **Also consider** GPT-6.1 Terra · Medium for “Adapt existing content” (Balanced, Higher quality outputs). For concise rewriting from supplied material. Compare audience fit, voice, and useful detail.

Summary of the other three tables (see the capture for the cells): ^[extracted]

- **3D and design** (Design a page or interface; Create editable 3D models; Animate a 3D model; Build interactive 3D experiences; Other): GPT-6.3 Astra in every Balanced and Higher-quality cell except Other (Balanced: GPT-6.2 Sol · High). "Animate a 3D model" is the only cell in all tables that recommends **Max** (GPT-6.3 Astra · Max, Higher quality outputs).
- **Research & analysis** (Analyze data and solve problems; Organize information and prioritize work; Search documents, messages, and emails; Research decisions and verify facts; Other): GPT-6.2 Sol at Medium/High for the analysis tasks with GPT-6.3 Astra · Extra high for the highest quality; GPT-6 Luna · Medium/High/Extra high for searching documents, messages, and emails; GPT-6 Luna and GPT-6.1 Terra for organizing information.
- **Computer use** (Find visible controls in an app; Update specified records in an app; Test an app or website; Other): GPT-6.1 Terra at Low/Medium (Medium/High for testing), GPT-6.2 Sol · High for the highest quality. No Astra cell.

Change that affects bench-router: the "Fix a well-scoped bug" row now recommends GPT-6.1 Terra · Low (Balanced) and GPT-6.2 Sol · Low (Higher quality outputs). The 2026-10-26 interactive capture had GPT-6 Luna · Medium and High for these two priorities; GPT-6 Luna now appears only in Lower latency & costs. Luna Medium and High are now recommended for "Make small edits to existing files" (Creating deliverables). ^[extracted]

### Experiment

> If you can, experiment using the same inputs to compare results and keep the lightest setting that meets your quality bar.

> Whenever a new model comes out, try revisiting your previous settings.

### Codex models page — checked 2026-12-17

- **Recommended models**: "If GPT-6.3 Astra appears in your model picker, choose it for demanding work across code, apps, or research. In Codex, try Astra to trace a bug across services, fix it, and test the change." "Choose GPT-6.2 Sol for everyday coding, writing, and work across several sources." (Link target removed from the first quote.) ^[extracted]
- **Model cards**: GPT-6.3 Astra and GPT-6.2 Sol in ChatGPT (web, mobile, desktop) and Codex (app and CLI); default context in Codex 272,000 tokens for GPT-6.3 Astra and 500,000 for GPT-6.2 Sol. ^[extracted]
- **Additional models**: GPT-6.2 Astra, "An earlier Astra model for complex coding and research tasks." (Codex default context 272,000 tokens). GPT-6.1 Sol is now "An earlier Sol model with a default context window of 500,000 tokens in Codex and ChatGPT." ^[extracted]
- **Context window**: "To increase the context window for GPT-6.3 Astra or GPT-6.2 Sol in Codex, set `model_context_window` in `config.toml`. The setting supports up to 872,000 tokens for either model." The 2026-12-04 page had said GPT-6.2 Astra and GPT-6.2 Sol "each support a context window of up to 1 million tokens". ^[extracted]
- **Pick a reasoning effort**: "For GPT-6.3 Astra, try **Light** (`low` in configuration) for a quick first pass. To generate tokens faster at the same effort, switch from Standard to Fast mode." "For GPT-6.2 Sol, start with the effort your client selects and adjust it based on the task. For Luna, start with **High**. For GPT-6 Astra, start with **Light** (`low` in configuration)." ^[extracted]
- **Max and Ultra** (unchanged rule): "**Max** gives the selected model more time to reason about a single task." "**Ultra** uses subagents to handle separate parts of a complex task in parallel. Choose it when you can divide the work into meaningful parts. Most tasks do not need Max or Ultra." "GPT-6 Luna supports reasoning efforts up to **Max**, but not **Ultra**." ^[extracted]
- **Persistent mode** (new): "With GPT-6.3 Astra, use Persistent mode when you want Codex to work through several stages of a task on its own." ^[extracted]
- **ChatGPT plans**: "The example shows a Pro account with **Light**, **Medium**, and **Pro** for GPT-6.3 Astra. On Plus, the Astra options are **Light** and **Medium**." ^[extracted]
- **Where each model shines**: "**GPT-6.3 Astra, for the hardest end-to-end work.**" (was "GPT-6.2 Astra or GPT-6 Astra" on 2026-12-04). ^[extracted]
- **Retirements**: the GPT-5.6 Sol and Terra notice is unchanged (switch on December 23 to GPT-6.2 Sol and GPT-6.1 Terra). The GPT-5.5 notice now names **GPT-6.2 Sol** (`gpt-6.2-sol`) as the replacement on Plus, Pro, Business, Enterprise, and Edu plans (was GPT-6.1 Sol). ^[extracted]
- Wording change: "ChatGPT Work" became "ChatGPT" throughout. ^[extracted]

### How bench-router uses this (guidelines revision 2026-12-17.1)

- `strategy` quotes the four "How to think about…" bullets plus the "lightest setting" rule. ^[extracted]
- Starting rows: the eight numbered combinations above, plus the earlier GPT-6.2 Astra Low/Medium/Extra high rows quoted from the 2026-11-26 capture (GPT-6.2 Astra stays available in Codex as an earlier model). ^[extracted]
- Table cells used as context rows: `gpt-6.1-terra:low` and `gpt-6.2-sol:low` ("Fix a well-scoped bug"; Software engineering, Balanced / Higher quality outputs), `gpt-6-luna:medium` and `gpt-6-luna:high` ("Make small edits to existing files"; Creating deliverables, Balanced / Higher quality outputs), and the first table cell of each remaining pair: `gpt-6.1-terra:high` ("Create a coordinated set of files from input data"; Creating deliverables, Lower latency & costs), `gpt-6.2-sol:high` and `gpt-6.3-astra:high` ("Create slides or spreadsheets"; Creating deliverables, Balanced / Higher quality outputs), `gpt-6.3-astra:max` ("Animate a 3D model"; 3D and design, Higher quality outputs; also kept as a Max escalation for other tasks). A (model, effort) the numbered list already describes keeps the list's text. ^[extracted]
- Model roles from "Meet the models" for GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra and GPT-6 Luna. Max and Ultra escalation lists now include GPT-6.3 Astra. ^[extracted]

## Limits

These are dated starting points. The page distinguishes product/version availability and does not establish a common score for competing vendors. Display labels such as "Extra high" and "Light" are not verified CLI flags or configured bench-router profile IDs. Apart from "start with **GPT-6.2 Sol** at medium reasoning effort" for most API workflows, the page names no default reasoning effort per model. ^[inferred]

## Related

- [[concepts/model-effort-selection]]
- [[synthesis/vendor-guided-model-selection]]
- [[concepts/facets/task]]
- [[references/openai-gpt-6-3-astra]]
- [[references/sources/openai-gpt-6-3-prompting]]
- [[references/sources/openai-gpt-6-3-release]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]

## Earlier guidance — checked 2026-12-04

The 2026-12-04 Codex models capture (`_raw/_archived/2026-12-04-openai-codex-models.md`) adds a retirement notice. On December 2, 2026, Codex removed GPT-5.6 Sol and GPT-5.6 Terra from the model picker for most users. From December 23 it switches affected threads automatically: GPT-5.6 Sol to GPT-6.2 Sol, and GPT-5.6 Terra to GPT-6.1 Terra. The Max and Ultra guidance is unchanged. The model-selection guide itself is byte-identical to the 2026-11-26 capture. ^[extracted]

## Earlier guidance — checked 2026-11-26

Two official guidance details from `developers.openai.com/api/docs/guides/model-selection.md` and `developers.openai.com/codex/models.md` supplement the 2026-11-18 capture. Superseded on 2026-12-17 where the current section differs. ^[extracted]

- **Explicit API workflow default**: *"For most API workflows, start with **GPT-6.2 Sol** at medium reasoning effort."* Use **GPT-6.2 Astra** for demanding engineering or analysis, **GPT-6.1 Terra** to interpret visual information (charts, screenshots), and **GPT-6 Luna** for small, repeatable tasks.
- **Codex & ChatGPT Work guidance**:
  - **Max vs Ultra**: **Max** allocates more single-task reasoning time when depth outweighs speed/usage; **Ultra** uses parallel subagents when complex work can be divided into meaningful parts (most tasks need neither). **GPT-6 Luna** supports reasoning efforts up to **Max**, but **not Ultra**.
  - **Codex starting effort & context**: For `GPT-6.2 Astra` or `GPT-6.2 Sol`, start with the client-selected default effort and adjust per task (both support up to 1M context via `model_context_window` in `config.toml`; `GPT-6.1 Sol` uses 500K by default in Codex/Work). Start `Luna` at **High**, and `GPT-6 Astra` at **Light** (`low`).
  - **Multi-agent & retirements**: `GPT-6.2 Astra` and `GPT-6.2 Sol` support subagent delegation via the Responses API Multi-agent beta. `GPT-5.3-Codex-Spark` retired on 2026-09-14, and `GPT-5.5` retired from ChatGPT-authenticated Codex on 2026-10-14 (replaced by `gpt-6.1-sol` on paid plans and `gpt-6-luna` on Free/Go).

See also [[references/sources/openai-specialized-models]] for `gpt-6-cyber`, `astra-for-law-6-2`, and Healthcare configurations.

## Earlier guidance — checked 2026-11-18

The Model Selection guide updated on 2026-11-17/18 to introduce **GPT-6.2 Astra** and **GPT-6.2 Sol** alongside **GPT-6.1 Terra** and **GPT-6 Luna**. ^[extracted]

- **GPT-6.2 Astra** (*Complex professional work*): "Create slides and spreadsheets that follow your templates, analyze scientific data, and design complex 3D parts."
  - **Low**: "Turning a clear brief into polished work that's ready to use."
  - **Medium**: "Planning and carrying out complex projects, adjusting the approach as new information comes in."
  - **Extra high**: "Solving open-ended problems that require weighing trade-offs and testing assumptions."
- **GPT-6.2 Sol** (*Efficient everyday work*): "Write and test code, draft clear documents, and complete multistep workflows across apps."
  - **Medium**: "Fixing bugs and adding features in an existing codebase, or drafting documents for review."
  - **Extra high**: "Working through multistep tasks that need testing and revision along the way."
- **GPT-6.1 Terra** (*Visual reasoning and computer use*): **Medium** — "Navigating desktop apps, updating records, and making focused fixes you can verify."
- **GPT-6 Luna** (*Frequent, bounded tasks*): **Low** / **Extra high** unchanged.

Across all six listed work types (3D and design, Software engineering, Data analysis, Creating deliverables, Computer use, Research decisions), the guide orders models from strongest fit to weakest fit as: `GPT-6.2 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna`. ^[extracted]

Related: [[concepts/model-effort-selection]], [[synthesis/vendor-guided-model-selection]], [[references/sources/openai-gpt-6-2-prompting]].

## Earlier guidance — checked 2026-11-13

The seven documented Luna/Sol/Astra starting combinations remain unchanged. Terra is recommended for concise writing from supplied material, defined-outcome computer use and scoped code fixes; the captured page does not prescribe a fixed Terra effort. Compare Terra and Sol with the same inputs and effort. Define acceptance criteria first; check writing quality, saved computer-use results and regression tests. Evaluate completion time including review and repair, then vary effort with the model and inputs held fixed. Interactive recommendations were not fully captured. Earlier interactive examples below remain dated historical evidence, not a fresh verification.

## Earlier guidance — checked 2026-10-24

Quoted verbatim from the 2026-10-24 capture; none of these passages is on the 2026-12-17 page. ^[extracted]

> If cost and latency aren’t a concern, you can default to Astra. To reduce costs or latency, use the guidance below to choose a model and reasoning effort for your needs.

> Try GPT-6.1 Terra for concise writing based on supplied material, computer-use tasks with a defined outcome, and scoped code fixes. Provide clear inputs, requirements, and a way to verify the result, such as checking saved records or running regression tests.

> Compare it with GPT-6.1 Sol on the same inputs and reasoning effort. For writing, judge audience fit, voice, and useful detail as well as accuracy and length. For computer use, check the saved result and the accuracy of the completion report.

| Model | Effort shown in the guide | Workload, verbatim |
|---|---|---|
| Luna | Low | Fine-grained edits, well-scoped problem-solving, and simple data extraction. |
| Luna | Extra high | Finding current context across multiple apps, prioritizing work, and solving problems with clear constraints. |
| GPT-6.1 Sol | Medium | Complex technical work and coordinated deliverables you expect to revise. |
| GPT-6.1 Sol | Extra high | Polished deliverables, connected visual systems, and decisions built from conflicting evidence. |
| Astra | Low | Concise writing and content adaptation that preserve facts and nuance. |
| Astra | Medium | Ambitious projects that need broad context, reliable interactions, and complete results. |
| Astra | Extra high | Demanding analysis and complex deliverables with exacting requirements. |

> A task you’re waiting on may need a faster setting than one that runs overnight.

## Sources

- [[_raw/_archived/2026-12-17-openai-model-selection]] — 2026-12-17 full Markdown capture: "Meet the models", GPT-6.3 Astra starting points, persistent reasoning, and per-task recommendation tables.
- [[_raw/_archived/2026-12-17-openai-codex-models]] — 2026-12-17 full Markdown capture: GPT-6.3 Astra flagship, GPT-6.2 Astra under "Additional models", 872,000-token context setting, Light first pass, Persistent mode.
- [[_raw/_archived/2026-11-26-openai-model-selection]] — 2026-11-26 full Markdown capture confirming GPT-6.2 Sol medium API default.
- [[_raw/_archived/2026-12-04-openai-codex-models]] — 2026-12-04 full Markdown capture adding the GPT-5.6 Sol and Terra retirement.
- [[_raw/_archived/2026-11-26-openai-codex-models]] — 2026-11-26 full Markdown capture of Codex Max/Ultra rules, context defaults, and retirements.
- [[_raw/_archived/2026-11-18-openai-model-selection]] — 2026-11-18 bounded text excerpt of the updated guide with GPT-6.2 Astra and Sol.
- [[_raw/_archived/2026-11-13-openai-model-selection]] — 2026-11-13 capture; extraction limitations are recorded in its frontmatter.
- [[_raw/_archived/2026-10-27-openai-model-selection]] — defuddle markdown capture of updated guide including GPT-6.1 Terra.
- [[_raw/_archived/2026-10-24-openai-model-selection]] — verbatim excerpts of every quoted row and sentence.
- [[_raw/_archived/2026-10-19-openai-model-selection]] — earlier bounded excerpt; canonical link and capture scope are recorded there.
