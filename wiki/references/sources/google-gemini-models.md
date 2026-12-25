---
title: >-
  Google Gemini model roles
category: references
tags: [source, agentic, coding]
sources: ["url:https://ai.google.dev/gemini-api/docs/models"]
created: 2026-10-19T01:52:29Z
updated: 2026-12-23T05:13:47Z
as_of: 2026-12-23
summary: >-
  Gemini Helium, Carbon and Neon model roles and dated earlier Gemini catalog entries.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.42
lifecycle: draft
lifecycle_changed: 2026-10-19
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-10-19-google-gemini-models|2026-10-19-google-gemini-models]]"
  - "[[_raw/_archived/2026-10-24-google-gemini-models|2026-10-24-google-gemini-models]]"
  - "[[_raw/_archived/2026-11-13-google-gemini-models|2026-11-13-google-gemini-models]]"
  - "[[_raw/_archived/2026-11-26-google-gemini-models|2026-11-26-google-gemini-models]]"
  - "[[_raw/_archived/2026-12-04-google-gemini-models|2026-12-04-google-gemini-models]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-models|2026-12-17-google-gemini-models]]"
  - "[[_raw/_archived/2026-12-23-google-gemini-models|2026-12-23-google-gemini-models]]"
---

# Google Gemini model roles

The official catalog describes model capabilities and intended uses. The following is a dated subset, not an exhaustive list or a price comparison.

> Historical 2026-11-26 guidance: For any new projects, use our latest models: Gemini 4 Hydrogen or 3.5 Flash-Lite.

(Wording as of the 2026-11-26 capture `_raw/_archived/2026-11-26-google-gemini-models.md`, unchanged in the 2026-12-17 capture; the 2026-10-24 page named 3.5 Flash-Lite or 3.8 Flash.)

> Most production apps should use a specific stable model.

| Model listed on 2026-10-24 | Published description, verbatim |
|---|---|
| Gemini 3.5 Flash-Lite | Our fastest, most cost-effective 3.5 model for high-throughput execution. |
| Gemini 3.8 Flash | Our most intelligent Flash model, engineered for long-horizon software engineering, autonomous agents, and complex enterprise workflows. (2026-11-26 page: "Our previous-generation Flash model for software engineering, autonomous agents, and complex enterprise workflows.") |
| Gemini 4 Argon | Our flagship reasoning model with a unified 1M context window and long decodes up to 1M tokens. |
| Gemini 3.1 Pro preview | Listed as `gemini-3.1-pro-preview` without a description; its preview status must remain explicit. |


## Current guidance — checked 2026-12-23

The current catalog includes `gemini-helium`. Consult [[references/sources/google-gemini-choosing-a-model]] for task roles and [[references/sources/google-gemini-thinking]] for thinking levels. Hydrogen remains listed. ^[extracted]

## Limits

A family label does not establish task success, actual spend, or availability in Antigravity or another agent harness. Thinking defaults and accepted levels belong to the specific model's configuration documentation. Model releases can change these roles.

## Related

- [[references/sources/google-gemini-thinking]]
- [[synthesis/vendor-guided-model-selection]]
- [[concepts/facets/task]]

## Historical guidance — checked 2026-12-17

The 2026-12-17 capture (`_raw/_archived/2026-12-17-google-gemini-models.md`) switches the `.md` endpoint from Markdoc `{% card %}` blocks to plain Markdown with `{#id}` heading anchors. The Gemini 4 descriptions of Carbon, Neon and Hydrogen are unchanged, and the Argon deprecation callout (automatic routing to `gemini-4-carbon` from December 15, 2026) is still present. ^[extracted]

Changes since 2026-12-04, none of them coding-agent models: ^[extracted]

- New **Gemini Live 1** (`gemini-live-1`, "Production real-time conversational audio and video model") and **Gemini Live Duplex 1** (`gemini-live-duplex-1`, v1beta full-duplex audio-visual model). The choosing-a-model upgrade table sends `gemini-3.8-live`, `gemini-3.8-live-extended-thinking` and `gemini-4-live` to `gemini-live-1`.
- New **Gemini Decision 2** (`gemini-decision-2`, "Latest multimodal decision model for calibrated yes/no, choice, and score decisions with zero output tokens"); `gemini-decision-1` is still listed.
- New **Gemini Transcribe 1** and **Gemini Transcribe Live 1**; Gemini 3.5 Transcribe is now "Previous-generation".
- New **Nano Banana 3** (`gemini-nano-banana-3`) and **Lyria 4** entries.
- `gemini-omni-1.1-flash` is no longer listed; Gemini Omni Flash still lists `gemini-omni-1.2-flash`.
- **Gemini 2.5 Flash Live** (`gemini-2.5-flash-native-audio-preview-12-2025`) is described as "Legacy Live API preview model for bidirectional voice and video agents (scheduled shutdown March 31, 2027). We recommend updating to Gemini Live 1."

`bench_router/guidelines.toml` adds `gemini-2.5-flash-native-audio-preview-12-2025` to the `gemini_models` source's `retired` list because of that shutdown notice. No configured profile uses it. ^[inferred]

**Gemini Titanium** (announced 2026-12-16) is not on this page, and neither is `gemini-4-helium`. Titanium is a restricted cybersecurity model; see [[synthesis/Research: Google Gemini Titanium]]. ^[extracted]

## Current guidance — checked 2026-12-04

The 2026-12-04 capture (`_raw/_archived/2026-12-04-google-gemini-models.md`) marks `gemini-4-argon` as deprecated. The catalog states that from December 15, 2026 it can no longer be selected in Google AI Studio and API requests route automatically to `gemini-4-carbon` at Carbon rates, and it points to `gemini-4-carbon` or `gemini-4-neon` as replacements. The Argon description card is gone from the page. It also lists two new real-time audio models, `gemini-4-live` and `gemini-4-live-translate`, and relabels `gemini-3.8-live` and `gemini-3.5-live-translate-preview` as previous generation. The `gemini-2.5-flash` and `gemini-2.5-pro` entries are gone. None of these are coding-agent models. ^[extracted]

The Argon role row in `guidelines.toml` keeps the text of its last card (2026-11-26) because no passage withdraws it, and profiles for the model still exist until the cutoff. Review those profiles after December 15. ^[inferred]

## Current guidance — checked 2026-11-26

The official catalog (`aistudio.google.com/docs/models.md`) now lists four Gemini 4 models — `gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen`, and `gemini-4-argon` — all with 1M context and `64K / 1M tokens` max output. **Gemini 4 Helium (`gemini-4-helium`) is not officially released**: `aistudio.google.com/docs/models/gemini-4-helium.md` returns HTTP 404, and it does not appear in `llms.txt`, `models.md`, or `choosing-a-model.md`; only unconfirmed community leaks/UI sightings exist. ^[extracted]

## Current guidance — checked 2026-11-19

Google released **Gemini 4 Neon** (`gemini-4-neon`) on 2026-11-18 between Hydrogen and Carbon. See [[references/sources/google-gemini-choosing-a-model]] for the updated official selection table (`gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-3.5-flash-lite`) and [[references/sources/google-gemini-4-neon-release]] for launch details.

## Current guidance — checked 2026-11-13

The catalog now lists Gemini 4 Carbon, Argon and Hydrogen. Carbon is described as the strongest reasoning model for complex software engineering, multimodal knowledge work, scientific reasoning and cybersecurity defense. Argon is the efficient frontier reasoning model, with faster responses and lower token spend per turn than Carbon across complex coding, agentic, math and science tasks. Hydrogen targets speed and efficiency for everyday coding and agentic workflows. Each lists 1M context and 65K / 1M output, with runtime conditions documented separately. Older model roles below remain dated historical evidence; a catalog role does not establish installed CLI availability or a cross-vendor ranking.

Related: [[concepts/model-effort-selection]], [[synthesis/vendor-guided-model-selection]].

## Sources

- [[_raw/_archived/2026-10-24-google-gemini-models]] — verbatim model descriptions and selection advice.
- [[_raw/_archived/2026-10-19-google-gemini-models]] — earlier bounded excerpt and canonical origin.

- [[_raw/_archived/2026-11-13-google-gemini-models]] — 2026-11-13 capture; extraction limitations are recorded in its frontmatter.
- [[_raw/_archived/2026-12-04-google-gemini-models]] — 2026-12-04 full Markdown capture: Argon deprecated, Gemini 4 Live models added.
- [[_raw/_archived/2026-11-26-google-gemini-models]] — 2026-11-26 full Markdown capture adding `gemini-4-neon` card and `64K / 1M` output notation.
- [[_raw/_archived/2026-12-17-google-gemini-models]] — 2026-12-17 full Markdown capture: plain-Markdown format, Gemini Live 1 / Live Duplex 1, Decision 2, Transcribe 1, Nano Banana 3, Gemini 2.5 Flash Live shutdown date; no Titanium.

- [[_raw/_archived/2026-12-23-google-gemini-models]] — complete current guide.
