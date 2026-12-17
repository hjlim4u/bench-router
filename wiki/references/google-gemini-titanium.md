---
title: >-
  Gemini Titanium
category: references
tags: [google, gemini, titanium, cybersecurity, model]
sources:
  - "url:https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/"
created: 2026-12-17T06:32:17Z
updated: 2026-12-17T06:32:17Z
as_of: 2026-12-17
summary: >-
  Google DeepMind's Gemini Titanium, a frontier cybersecurity model announced 2026-12-16 for vetted Fairwind Beacon partners only; no public model ID, not routed by bench-router.
provenance:
  extracted: 0.85
  inferred: 0.15
  ambiguous: 0.0
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Gemini Titanium

**Gemini Titanium** is Google's "frontier cybersecurity model with state-of-the-art performance for cyber defense," announced on **2026-12-16**. ^[extracted] It is a restricted-access specialist model, not a general-purpose coding tier. ^[inferred]

## Specifications & Pricing

- **Model ID**: none published. The public Gemini API models, choosing-a-model and thinking pages captured on 2026-12-17 do not list Titanium. ^[extracted]
- **Thinking levels**: none published. ^[extracted]
- **Pricing**: $6 / 1M input tokens, $30 / 1M output tokens. ^[extracted]
- **Access**: approved partners in the Fairwind Beacon tier of the Fairwind Program (vetted critical infrastructure operators, allied governments, and authorized red-team and security research providers). ^[extracted]
- **Surfaces**: Fairwind Beacon via API now; Gemini for business via API for more select partners as the rollout progresses; CodeMender "in the coming weeks"; Wiz Red Agent. ^[extracted]
- **Headline benchmarks** (Google-reported): SEC-bench Pro 92.2% pass@1, ExploitBench PLUS 63.5%, SRE-Bench 99.2%, +14.6 points over Gemini 4 Neon on WebExploitBench v1.2 and an internal pentesting benchmark, Gray Swan IPI 2.0 ASR@15 0.3% (Neon 2.3%). ^[extracted]

## bench-router status

Not routed: no profile and no `guidelines.toml` row. Revisit if Google lists Titanium with a model ID on the public models page. See [[synthesis/Research: Google Gemini Titanium]]. ^[inferred]

## Related Concepts & Sources

- [[concepts/model-effort-selection]]
- [[synthesis/vendor-guided-model-selection]]
- [[references/google-gemini-4-neon]]
- [[references/sources/google-gemini-titanium-release]]
- [[references/sources/google-gemini-models]]
- [[synthesis/Research: Google Gemini Titanium]]

## Sources

- [[_raw/_archived/2026-12-17-google-blog-gemini-titanium]] — launch post (2026-12-16).
- [[_raw/_archived/2026-12-17-google-gemini-models]] — public models page; Titanium absent.
