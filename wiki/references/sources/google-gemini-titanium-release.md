---
title: >-
  Google: Advancing frontier cyber defense with Gemini Titanium
category: references
tags: [source, google, gemini, titanium, cybersecurity, benchmarks]
sources:
  - "url:https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/"
source_url: "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/"
created: 2026-12-17T06:32:17Z
updated: 2026-12-17T06:32:17Z
as_of: 2026-12-17
summary: >-
  Google's 2026-12-16 announcement of Gemini Titanium, a frontier cybersecurity model available only to vetted partners through the new Fairwind Beacon tier: access, pricing, rollout, and Google-reported cyber benchmarks.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.67
lifecycle: draft
lifecycle_changed: 2026-12-17
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-12-17-google-blog-gemini-titanium|2026-12-17-google-blog-gemini-titanium]]"
---

# Google: Advancing frontier cyber defense with Gemini Titanium

Google announced **Gemini Titanium** on **2026-12-16** as "our frontier cybersecurity model with state-of-the-art performance for cyber defense." It is "available to approved partners through the new Fairwind Beacon tier" of the Fairwind Program. ^[extracted]

The post names no API model ID and no thinking levels. ^[extracted] Every figure below is reported by Google; none is an independent evaluation. ^[inferred]

## Access, Pricing & Rollout

- **Access**: Fairwind Beacon is "a dedicated, more tightly governed tier requiring additional vetting." Access "is reserved for approved critical infrastructure operators, allied governments, and authorized red-team and security research providers that meet these additional review standards." The core Fairwind tier continues to serve vetted enterprises, AppSec and SOC teams, and defensive security vendors with safeguarded Gemini models. ^[extracted]
- **Pricing**: "$6 per million input tokens and $30 per million output tokens." ^[extracted]
- **Rollout**: Select cybersecurity partners and critical infrastructure customers have access now through Fairwind Beacon. More select partners, government agencies, and critical infrastructure providers "will be able to access the model in Gemini for business via API as the rollout progresses." It comes to **CodeMender** "in the coming weeks" for Fairwind Beacon partners and will power **Wiz Red Agent** (including swarm web pentesting) and Wiz's Scan for Good. Google is "working on safely expanding access to Titanium through agents like CodeMender and Red Agent beyond the Fairwind Beacon tier." ^[extracted]
- **Safeguards**: CBRN and anti-distillation protections "remain active across the stack, while cyber-misuse controls are configurable for authorized security testing in Fairwind Beacon." ^[extracted]

## Designed Capabilities

Google lists seven cyber defense capabilities: vulnerability discovery, exploitation, penetration testing, patching, reverse engineering of malware, security operations, and AI red teaming. The last three are described as "new cybersecurity capabilities not previously trained into Gemini models." ^[extracted]

## Reported Benchmarks (Google-reported)

| Benchmark | Reported result |
|---|---|
| SEC-bench Pro | 92.2% pass@1 |
| ExploitBench PLUS | 63.5% successful Chrome arbitrary code executions; 100% on the earlier ExploitBench V8 |
| WebExploitBench v1.2 and an internal autonomous pentesting benchmark | "a significant uplift of 14.6 percentage points over Gemini 4 Neon" |
| CWE-Bench v2 | "state-of-the-art performance" (no number given) |
| SRE-Bench | 99.2% success rate |
| PostExploitBench | Tops the public leaderboard with 40% fewer tool calls than Neon (no score given) |
| Internal Cyber Range Investigation | Improves over other Gemini models with 16% fewer tool calls than Neon |
| Internal AI red-teaming evals | 65.3% attack success on prompt-injection red teaming; 58.4% on cyber jailbreaking |
| Gray Swan Indirect Prompt Injection 1.0 | 0.0% attack success rate |
| Gray Swan Indirect Prompt Injection 2.0 | 0.3% ASR@15 (lower is better), versus 2.3% for Neon |

All rows are extracted from the post. ^[extracted]

## Reported Field Results

- **Chrome / CodeMender**: 5x more verified vulnerabilities than competing models in its class, including "140 previously unknown vulnerabilities"; higher-quality patches than other leading models in over 97% of cases. ^[extracted]
- **Wiz Red Agent**: from initial clue to a full proxy allowlist bypass in 15 minutes in a single run, where "370+ prior agent-hours had found zero critical findings." ^[extracted]
- **Mandiant**: rebuilt nearly 99.05% of a standalone program byte-for-byte (under 1% with Google's prior cyber model); reached all known privilege escalation paths on a 9-computer, 37-vulnerability test network in under two hours. ^[extracted]
- **Google SecOps**: 85.2% on real customer alert benchmarks and 79.9% on simulated root-cause analysis, more than 2.3x faster than the prior top-scoring model. ^[extracted]
- **Early researcher test**: five researchers or groups, 48 hours, "more than 100 zero-days on critical systems across the internet," all going through responsible disclosure. ^[extracted]

## Related

- [[references/google-gemini-titanium]]
- [[references/sources/google-gemini-4-neon-release]]
- [[references/sources/google-gemini-models]]
- [[synthesis/Research: Google Gemini Titanium]]

## Sources

- [[_raw/_archived/2026-12-17-google-blog-gemini-titanium]] — verbatim article body of the 2026-12-16 Google blog post (byline, share widgets and newsletter footer omitted).
