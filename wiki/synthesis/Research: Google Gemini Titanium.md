---
title: >-
  Research: Google Gemini Titanium
category: synthesis
tags: [google, gemini, titanium, cybersecurity, model-selection, benchmarks, research]
sources:
  - "url:https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/"
  - "url:https://aistudio.google.com/docs/models.md"
  - "url:https://aistudio.google.com/docs/choosing-a-model.md"
  - "url:https://aistudio.google.com/docs/thinking.md"
created: 2026-12-17T06:32:17Z
updated: 2026-12-17T06:32:17Z
as_of: 2026-12-17
summary: >-
  Gemini Titanium (announced 2026-12-16): restricted Fairwind Beacon access, Google-reported cyber benchmarks against Gemini 4 Neon, absence from the public Gemini API guides, and the decision not to route it in bench-router.
provenance:
  extracted: 0.75
  inferred: 0.25
  ambiguous: 0.0
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
snapshots:
  - "[[_raw/_archived/2026-12-17-google-blog-gemini-titanium|2026-12-17-google-blog-gemini-titanium]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-models|2026-12-17-google-gemini-models]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-choosing-a-model|2026-12-17-google-gemini-choosing-a-model]]"
  - "[[_raw/_archived/2026-12-17-google-gemini-thinking|2026-12-17-google-gemini-thinking]]"
---

# Research: Google Gemini Titanium

## Overview

Google announced **Gemini Titanium** on **2026-12-16** as its frontier cybersecurity model. Approved partners get access through **Fairwind Beacon**, a new, more tightly governed tier of the Fairwind Program for vetted critical infrastructure operators, allied governments, and authorized red-team and security research providers. Pricing is **$6 / $30** per 1M input / output tokens. It comes to CodeMender "in the coming weeks" and will power Wiz Red Agent. ^[extracted] [[references/sources/google-gemini-titanium-release]]

## Key Findings

- **Not a public API model yet**: The Gemini API models, choosing-a-model and thinking pages captured on 2026-12-17 do not mention Titanium. The launch post gives no model ID and no thinking levels. ^[extracted]
- **Cyber benchmarks (Google-reported)**: SEC-bench Pro **92.2%** pass@1; ExploitBench PLUS **63.5%** Chrome ACEs; SRE-Bench **99.2%**; **+14.6 points** over Gemini 4 Neon on WebExploitBench v1.2 and an internal pentesting benchmark; Gray Swan IPI 2.0 ASR@15 **0.3%** versus **2.3%** for Neon; **0.0%** on Gray Swan IPI 1.0. ^[extracted] [[references/sources/google-gemini-titanium-release]]
- **Compared with Neon's launch claims**: Neon's 2026-11-18 post reported **90.5%** on SEC-bench Pro and **51.26%** on WebExploitBench v1.2. ^[extracted] [[references/sources/google-gemini-4-neon-release]] Both figures come from Google, so the gap is vendor-reported, not an independent comparison. ^[inferred]
- **Field results (Google-reported)**: 140 previously unknown Chromium vulnerabilities found through CodeMender, and more than 100 zero-days reported by five researchers or groups in a 48-hour early test. ^[extracted]

## bench-router decision — not routed (2026-12-17)

bench-router adds **no profile and no `guidelines.toml` row** for Gemini Titanium. ^[inferred]

- The public Gemini API pages that `guidelines.toml` cites as Gemini sources (models, choosing-a-model, thinking) do not list it, so no captured model role or thinking default exists to quote. ^[extracted]
- No model ID is published, so no profile could name it. ^[extracted]
- Access needs Fairwind Beacon vetting, which a general coding-agent router cannot assume. ^[inferred]

Revisit this decision when Google lists Titanium with a model ID on the public models page (`aistudio.google.com/docs/models.md`), or when it reaches Gemini for business through a channel a configured CLI can call. ^[inferred]

## Core Concepts

- [[concepts/model-effort-selection]] — matching model tier and thinking level to the task.
- [[synthesis/vendor-guided-model-selection]] — cross-vendor official selection guidance.

## Entities & Tools

- [[references/google-gemini-titanium]] — access, pricing and status of Gemini Titanium.
- [[references/google-gemini-4-neon]] — the general model Google compares Titanium against.

## Contradictions & Open Questions

- **Gray Swan IPI versions**: Neon's launch post reported a **0.0%** attack success rate on "Gray Swan's IPI benchmark" at its highest thinking level with real-time safeguards. The Titanium post gives Neon **2.3%** on the newer, harder **IPI Benchmark 2.0** (ASR@15). The two figures measure different benchmark versions and are not a regression claim. ^[inferred]
- **WebExploitBench uplift scope**: The +14.6-point uplift is stated for "WebExploitBench v1.2 and our internal autonomous pentesting benchmark" together, so a Titanium WebExploitBench score cannot be derived from Neon's 51.26%. ^[inferred]
- **CWE-Bench v2 and PostExploitBench**: The post claims state-of-the-art or leaderboard-topping results without giving numbers. ^[extracted]
- **No independent evaluation**: Artificial Analysis, Vals AI and similar sources had no Titanium results in this refresh's captures. ^[inferred]

## Sources

- [[_raw/_archived/2026-12-17-google-blog-gemini-titanium]] — launch post, verbatim article body.
- [[_raw/_archived/2026-12-17-google-gemini-models]] — public models page; Titanium absent.
- [[_raw/_archived/2026-12-17-google-gemini-choosing-a-model]] — selection guide; Titanium absent.
- [[_raw/_archived/2026-12-17-google-gemini-thinking]] — thinking guide; Titanium absent.
- [[_raw/_archived/2026-11-19-google-blog-introducing-gemini-4-neon]] — Neon launch figures used for comparison.
