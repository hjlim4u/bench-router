---
title: >-
  Vendor-guided model selection — research map
category: synthesis
tags: [agentic, reasoning, coding]
sources:
  - "url:https://developers.openai.com/api/docs/guides/model-selection"
  - "url:https://platform.claude.com/docs/en/about-claude/models/choosing-a-model"
  - "url:https://platform.claude.com/docs/en/build-with-claude/effort"
  - "url:https://ai.google.dev/gemini-api/docs/models"
  - "url:https://ai.google.dev/gemini-api/docs/thinking"
  - "conversation:2026-10-19"
  - "conversation:2026-10-22"
created: 2026-10-19T01:52:29Z
updated: 2026-12-17T06:32:17Z
as_of: 2026-12-17
summary: >-
  Entry point for official vendor guidance, the current bench-router policy audit, and a proposed approach to selecting model/effort configurations.
provenance:
  extracted: 0.6
  inferred: 0.4
  ambiguous: 0.0
base_confidence: 0.42
lifecycle: draft
lifecycle_changed: 2026-10-19
tier: core
snapshots:
  - "[[_raw/_archived/2026-10-19-openai-model-selection|2026-10-19-openai-model-selection]]"
  - "[[_raw/_archived/2026-10-19-anthropic-model-selection|2026-10-19-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-10-19-anthropic-effort|2026-10-19-anthropic-effort]]"
  - "[[_raw/_archived/2026-10-19-google-gemini-models|2026-10-19-google-gemini-models]]"
  - "[[_raw/_archived/2026-10-19-google-gemini-thinking|2026-10-19-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-10-19-routing-research-context|2026-10-19-routing-research-context]]"
  - "[[_raw/_archived/2026-11-13-anthropic-fable-5-2-prompting|2026-11-13-anthropic-fable-5-2-prompting]]"
  - "[[_raw/_archived/2026-11-13-google-gemini-thinking|2026-11-13-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-11-13-openai-model-selection|2026-11-13-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-18-openai-model-selection|2026-11-18-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-18-openai-latest-model-gpt-6-2|2026-11-18-openai-latest-model-gpt-6-2]]"
  - "[[_raw/_archived/2026-11-26-google-gemini-choosing-a-model|2026-11-26-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-11-26-google-gemini-thinking|2026-11-26-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-11-26-anthropic-effort|2026-11-26-anthropic-effort]]"
  - "[[_raw/_archived/2026-11-26-anthropic-model-selection|2026-11-26-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-12-17-anthropic-model-selection|2026-12-17-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-12-17-anthropic-effort|2026-12-17-anthropic-effort]]"
  - "[[_raw/_archived/2026-12-17-anthropic-fable-5-2-prompting|2026-12-17-anthropic-fable-5-2-prompting]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-models|2026-12-17-google-gemini-models]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-choosing-a-model|2026-12-17-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-thinking|2026-12-17-google-gemini-thinking]]"
  - "[[_raw/_archived/2026-12-17-google-blog-gemini-titanium|2026-12-17-google-blog-gemini-titanium]]"
  - "[[_raw/_archived/2026-11-26-openai-model-selection|2026-11-26-openai-model-selection]]"
  - "[[_raw/_archived/2026-11-26-openai-codex-models|2026-11-26-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-17-openai-model-selection|2026-12-17-openai-model-selection]]"
  - "[[_raw/_archived/2026-12-17-openai-codex-models|2026-12-17-openai-codex-models]]"
  - "[[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3|2026-12-17-openai-latest-model-gpt-6-3]]"
---

# Vendor-guided model selection — research map

Official guidance supplies starting recommendations. The routing audit and original proposal retain their 2026-10-19 evidence scope. The project overview links current policy documentation; a separate multi-agent proposal covers pattern selection and workflow evidence.

## Read by question

| Question | Owner page |
|---|---|
| Which official OpenAI model/effort combinations were found? | [[references/sources/openai-model-selection]] |
| How does Anthropic choose a starting model? | [[references/sources/anthropic-model-selection]] |
| How does Claude effort depend on the model? | [[references/sources/anthropic-effort]] |
| How does Google position Gemini models? | [[references/sources/google-gemini-models]] |
| Which thinking level fits a Gemini workload? | [[references/sources/google-gemini-thinking]] |
| Why separate model and effort decisions? | [[concepts/model-effort-selection]] |
| What does bench-router currently calculate? | [[projects/bench-router/synthesis/routing-selection-audit]] |
| How could the findings inform routing? | [[projects/bench-router/synthesis/vendor-guided-routing-proposal]] |
| When should collaboration patterns be selected, and which benchmark evidence matters? | [[projects/bench-router/synthesis/multi-agent-pattern-selection]] |

## Findings

The inspected OpenAI guide offers workload/configuration examples. Anthropic separates model choice from model-specific effort tuning. Google documents model roles and workload-based thinking guidance. None of these inspected pages supplies a calibrated formula for comparing all three providers.

Vendor recommendations can narrow plausible configurations; workflow evidence is still needed to establish that a candidate meets a project's requirements. Treating recommendations as priors preserves their usefulness without presenting them as measured cross-vendor superiority. ^[inferred]

## Evidence boundaries

| Evidence | Supported conclusion | Unsupported shortcut |
|---|---|---|
| Official recommendation | A vendor recommends a configuration for a workload | It must beat another provider |
| Public benchmark | Performance under recorded evaluation conditions | Success probability for this repository task |
| Code inspection | The current policy uses particular inputs and constants | The constants are empirically optimal |
| Proposed routing procedure | A reviewable design derived from these findings | The procedure is already implemented or validated |

These boundaries are research interpretations. ^[inferred]

## Open questions

- Which model/effort combinations are actually available in each configured CLI?
- What quality criterion and representative workload should guide selection?
- How should unresolved candidates be compared when task-specific measurements are missing?
- Who will maintain source dates and review changed vendor recommendations?

## Related

- [[projects/bench-router/bench-router]]
- [[concepts/facets/task]]
- [[concepts/facets/difficulty]]
- [[concepts/facets/agent_signal]]

## Google update (2026-12-23)

Gemini Helium (`gemini-helium`) is listed for high-volume work, parallel subagents, and complex everyday tasks. Its API thinking default is `high` and five levels are supported. Hydrogen remains listed and Google recommends Helium as an upgrade. [[references/sources/google-gemini-choosing-a-model]] [[references/sources/google-gemini-thinking]] ^[extracted]

## Anthropic update (2026-12-23)

Opus 5.6 and Sonnet 5.6 replace 5.5 in the official selection matrix. Both default to medium effort; Sonnet 5.6 differs from Sonnet 5.5, which defaulted to high. Validate effort against the actual task. See [[references/sources/anthropic-model-selection]] and [[references/sources/anthropic-effort]]. ^[extracted]

## OpenAI update (2026-12-17)

**GPT-6.3 Astra** (released 2026-12-11) replaces GPT-6.2 Astra in OpenAI's model-selection guide and as the Codex flagship; GPT-6.2 Astra stays in Codex as "An earlier Astra model for complex coding and research tasks." The API default is unchanged: "For most API workflows, start with **GPT-6.2 Sol** at medium reasoning effort." The Astra bullet now reads "Choose **GPT-6.3 Astra** to trace a bug across services, build an interface from a mockup, or test a research hypothesis with code." ^[extracted]

- **Starting points**: GPT-6.3 Astra Low / Medium / Extra high with new texts ("Turning a clear brief into polished work that follows your existing style and conventions.", "Revising an app to match a mockup while keeping its existing features working.", "Comparing conflicting studies and testing which assumptions could change your decision."). Luna, Terra and Sol rows are unchanged since 2026-11-26. ^[extracted]
- **Roles**: a new "Meet the models" list labels GPT-6.3 Astra "Coding, design, and research", GPT-6.2 Sol "Efficient everyday work", GPT-6.1 Terra "Visual reasoning and computer use" and GPT-6 Luna "Frequent, bounded tasks". ^[extracted]
- **Per-task tables**: the page now prints the "Find the right model for your workflow" tables. "Fix a well-scoped bug" (Software engineering) changed from GPT-6 Luna · Medium / High (2026-10-26 interactive capture) to GPT-6.1 Terra · Low (Balanced) and GPT-6.2 Sol · Low (Higher quality outputs); Luna keeps only the Lower latency & costs cell. ^[extracted]
- **Persistent reasoning**: "For tasks that need many rounds of testing, use persistent reasoning in the Responses API instead of setting a fixed reasoning effort. This gives GPT-6.3 Astra up to 24 hours to work." It is a mode, not an effort level. ^[extracted]
- **Codex**: "For GPT-6.3 Astra, try **Light** (`low` in configuration) for a quick first pass." Max/Ultra rules are unchanged. ^[extracted]

bench-router (`guidelines.toml` revision `2026-12-17.1`) adds the GPT-6.3 Astra starting rows, keeps the GPT-6.2 Astra rows from the 2026-11-26 capture, takes the four "Meet the models" roles, adds GPT-6.3 Astra to Max/Ultra escalation, and uses table cells as context rows (`gpt-6.1-terra:low` and `gpt-6.2-sol:low` for "Fix a well-scoped bug"; `gpt-6-luna:medium` / `high` for "Make small edits to existing files"). The bundled `codex-astra-medium` profile now runs `gpt-6.3-astra`. ^[extracted]

See [[references/sources/openai-model-selection]], [[references/sources/openai-gpt-6-3-prompting]], [[references/openai-gpt-6-3-astra]] and [[synthesis/Research: OpenAI GPT-6.3 Astra]].

## Google and Anthropic update (2026-12-17)

**Google.** The models, choosing-a-model and thinking guides keep the roles and thinking defaults of Gemini 4 Hydrogen, Neon and Carbon, Gemini 3.8 Flash and Gemini 3.5 Flash-Lite. `gemini-4-argon` is gone from the thinking-level table; its deprecation callout (routing to Carbon since 2026-12-15) remains on the models page. New entries are all non-coding models: `gemini-decision-2`, `gemini-live-1`, `gemini-live-duplex-1`, `gemini-transcribe-1` / `gemini-transcribe-live-1` and `gemini-nano-banana-3`. Gemini 2.5 Flash Live (`gemini-2.5-flash-native-audio-preview-12-2025`) has a "scheduled shutdown March 31, 2027". ^[extracted] `guidelines.toml` adds that ID to the `gemini_models` `retired` list. ^[inferred]

**Gemini Titanium** (announced 2026-12-16) is a frontier cybersecurity model for vetted Fairwind Beacon partners, priced at $6 / $30 per 1M input / output tokens. It is absent from all three public Gemini API guides and has no published model ID or thinking levels. ^[extracted] bench-router therefore leaves it unrouted, with no profile or guideline row, until Google lists it on the public models page. ^[inferred] See [[synthesis/Research: Google Gemini Titanium]].

**Anthropic.** The choosing-a-model matrix now gives Claude Sonnet 5.5 "Speed and capability for well-scoped coding, agent, and enterprise workloads", with "Bug fixes, targeted code generation, data analysis, content creation, visual understanding, agentic tool use" as examples (previously "everyday" workloads starting with "Code generation"). ^[extracted] The Sonnet 5.5 role in `guidelines.toml` quotes the new row. ^[inferred] The effort page and the Fable 5.2 prompting guide keep their effort recommendations; the prompting guide adds a prefix-check note and a `cryptanalysis` refusal category. ^[extracted]

See [[references/sources/google-gemini-models]], [[references/sources/google-gemini-choosing-a-model]], [[references/sources/google-gemini-thinking]], [[references/sources/anthropic-model-selection]], [[references/sources/anthropic-effort]] and [[references/sources/anthropic-prompting-fable-5-2]].

## Historical vendor calibration (2026-11-26)

Google's official model-selection and thinking guides (`aistudio.google.com/docs/choosing-a-model.md`, `thinking.md`, `models.md`) now position **Gemini 4 Hydrogen** (`high` default; `low`/`medium`/`high`/`xhigh`) as the everyday default, **Gemini 4 Neon** (released 2026-11-18; `high` default; `low`/`medium`/`high`/`xhigh`) between Hydrogen and Carbon for complex high-frequency engineering, and **Gemini 4 Carbon** (`medium` default; `low`/`medium`/`high`; promo $2/$10 thru 2026-11-30, $4/$20 from 2026-12-01) for the hardest architecture, debugging, and security work. `gemini-4-argon` remains in the catalog (`medium` default; `low`/`medium`/`high`). **Gemini 4 Helium** is not officially released (404 on official docs; unconfirmed rumors only). ^[extracted]

See [[references/sources/google-gemini-choosing-a-model]], [[references/sources/google-gemini-thinking]], [[references/sources/google-gemini-models]], [[synthesis/Research: Google Gemini 4 Neon]], and [[synthesis/Research: Google Gemini 4 Lineup and Benchmark Status (Nov 2026)]].

For **Anthropic**, the full `.md` effort guide (`platform.claude.com/docs/en/build-with-claude/effort.md`) restores per-model tabs across all five levels: **Fable 5.2** and **Mythos 5.2** default to `high` (always-on adaptive thinking; reserve `max` for ceiling checks), **Opus 5.5** defaults to `medium` (always-on adaptive thinking; `disabled` returns HTTP 400), **Sonnet 5.5** defaults to `high` (uses `between_tools` rather than `disabled`, 400 at `xhigh`/`max`), and **Haiku 5.5** defaults to `medium` (`disabled` allowed at `high` or below; `low` skips checks in long agent prompts). All five support cache-preserving per-message `output_config.effort` changes under adaptive thinking. No Claude 5.6 or Fable 5.3 has been released. ^[extracted]

For **OpenAI** (superseded on 2026-12-17 where the OpenAI update above differs), `model-selection.md` explicitly recommends starting most API workflows with **GPT-6.2 Sol** at `medium` reasoning effort, and `codex/models.md` distinguishes **Max** (longer single-task reasoning) from **Ultra** (parallel subagents for decomposable work; unsupported on **GPT-6 Luna**). Released specialized/domain offerings absent from general tables include **GPT-6 Cyber** (`gpt-6-cyber`, restricted Daybreak Red), **Astra for Law 6.2** (`astra-for-law-6-2`), and Nov 24 **Healthcare** API configurations. ^[extracted]

See [[references/sources/anthropic-effort]], [[references/sources/anthropic-model-selection]], [[references/sources/openai-model-selection]], [[references/sources/openai-specialized-models]], and [[synthesis/Research: Anthropic and OpenAI Unreflected Models and Benchmarks (Nov 2026)]].

## Earlier vendor calibration (2026-11-18)

OpenAI's 2026-11-17 release of GPT-6.2 Astra and GPT-6.2 Sol updates its model-selection table to place `GPT-6.2 Astra` (`low`, `medium`, `xhigh`) and `GPT-6.2 Sol` (`medium`, `xhigh`) ahead of `GPT-6.1 Terra` (`medium`) and `GPT-6 Luna` across all six work categories, with `medium` as the recommended integration starting effort and `none`/`minimal` unsupported on GPT-6.2. ^[extracted]

See [[references/sources/openai-model-selection]], [[references/sources/openai-gpt-6-2-prompting]], and [[synthesis/Research: OpenAI GPT-6.2 Astra and GPT-6.2 Sol]].

## Earlier vendor calibration (2026-11-13)

Fable 5.2 starts at high, with xhigh conditional on measured gains and max reserved for ceiling measurement or rare unconstrained work. Gemini 4 Hydrogen starts at high for complex work and reserves xhigh for cases where high falls short. Terra has a published workload role but no fixed effort recommendation in the new capture. Preserve role-only guidance rather than inventing a vendor-endorsed effort. ^[inferred]

See [[references/sources/anthropic-prompting-fable-5-2]], [[references/sources/google-gemini-thinking]] and [[references/sources/openai-model-selection]].

## Sources

- [[_raw/_archived/2026-10-19-openai-model-selection]]
- [[_raw/_archived/2026-10-19-anthropic-model-selection]]
- [[_raw/_archived/2026-10-19-anthropic-effort]]
- [[_raw/_archived/2026-10-19-google-gemini-models]]
- [[_raw/_archived/2026-10-19-google-gemini-thinking]]
- [[_raw/_archived/2026-10-19-routing-research-context]]

Source captures contain bounded excerpts and origin links, not complete copies of the official documents.

- [[_raw/_archived/2026-11-13-anthropic-fable-5-2-prompting]]

- [[_raw/_archived/2026-11-13-google-gemini-thinking]]

- [[_raw/_archived/2026-11-13-openai-model-selection]]
- [[_raw/_archived/2026-11-26-google-gemini-choosing-a-model]]
- [[_raw/_archived/2026-11-26-google-gemini-thinking]]
- [[_raw/_archived/2026-11-26-anthropic-effort]]
- [[_raw/_archived/2026-11-26-anthropic-model-selection]]
- [[_raw/_archived/2026-12-17-anthropic-model-selection]]
- [[_raw/_archived/2026-12-17-anthropic-effort]]
- [[_raw/_archived/2026-12-17-anthropic-fable-5-2-prompting]]
- [[_raw/_archived/2026-12-17-google-gemini-models]]
- [[_raw/_archived/2026-12-17-google-gemini-choosing-a-model]]
- [[_raw/_archived/2026-12-17-google-gemini-thinking]]
- [[_raw/_archived/2026-12-17-google-blog-gemini-titanium]]
- [[_raw/_archived/2026-11-26-openai-model-selection]]
- [[_raw/_archived/2026-11-26-openai-codex-models]]
- [[_raw/_archived/2026-12-17-openai-model-selection]]
- [[_raw/_archived/2026-12-17-openai-codex-models]]
- [[_raw/_archived/2026-12-17-openai-latest-model-gpt-6-3]]
