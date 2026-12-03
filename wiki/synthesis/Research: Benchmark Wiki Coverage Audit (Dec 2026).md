---
title: >-
  Research: Benchmark Wiki Coverage Audit (Dec 2026)
category: synthesis
tags: [benchmark, lmarena, hf-official, coverage, research]
sources:
  - "url:https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset"
  - "url:https://huggingface.co/api/datasets?filter=benchmark:official"
  - "url:https://themodelgap.com/data/benchmarks.json"
  - "url:https://openrouter.ai/benchmarks"
  - "url:https://arena.ai/blog/leaderboard-changelog"
  - "url:https://arena.ai/resources/agent-arena-signals"
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
summary: >-
  Audit as of 2026-12-03 of every benchmark source the wiki indexes against its live catalog: TMG complete, Arena agent refresh and 18 new HF benchmarks were missing and are now filed.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# Research: Benchmark Wiki Coverage Audit (Dec 2026)

## Overview

The wiki's units were built from source snapshots taken on 2026-10-17 (Arena, The Model Gap, HF) and 2026-10-30 (OpenRouter). This audit compared each source's live catalog on 2026-12-03 with the units on the benchmark pages. The Model Gap matched exactly. Against the snapshots, Arena and HF were complete apart from one duplicate category. Since then, Arena restructured its Agent leaderboard (2026-11-18) and the HF official list grew from 49 to 67 datasets; neither change was in the wiki.

## Key Findings

**Complete, no action**

- The Model Gap: all 14 benchmarks and every variant in `scores.json` (395 rows) have `mg:` units, and `status`, `trust_grade` and `meaningful_gap` equal the live `lifecycle`, `trust_grade` and `meaningful_gap` for all 14 ([[references/sources/themodelgap-data]]).
- Arena text, vision and document: every category in `text_style_control` (29), `vision_style_control` (11) and `document_style_control` (1) has a unit. `text_factuality` has 29 categories, but only `overall` is registered, and [[entities/benchmarks/lmarena-factuality]] already records that choice.
- HF mirrors: the 9 HF official datasets without their own page (`cais/hle`, `SWE-bench/SWE-bench_Verified`, …) are mirrors of TMG benchmarks and are attached to the matching `mg/` page as sources, as the vault schema requires.
- OpenRouter: only the two classic leaderboards are collected. [[references/sources/openrouter-benchmarks]] states that search, VGI, artifact, media and router boards are not collected, and why.

**Missing, now filed**

- Arena Agent refresh of 2026-11-18 ([[entities/benchmarks/lmarena-agent]]). Arena added six indexes, renamed Confirmed Success to Task Completion, retired Tool Hallucination and anchored scores to established models. The HF dataset gained `agent_capability`, `agent_task_outcome` and `agent_tool_efficiency` (`overall`, `code`, `work`, `chat`; 69 models each on 2026-11-22). These configs use an `index_score` column instead of `score`.
  - 12 `candidate` units were added. `arena_spec` collects candidates too, so `parse_arena` in `bench_router/data.py` now reads `index_score`; without that change the whole Arena refresh would fail.
  - `arena:agent_tool_hallucination/overall` went from `active` to `archive` (`status = "saturated"`). It was still active, but every row now lies between about 0.0105 and 0.0126.
  - Inferred from the data, not stated by Arena: `agent_capability/overall` ranks models exactly as `agent/overall` does, and the `agent_tool_efficiency` `raw_score` ranks them exactly as `agent_bash_reliability` does. ^[inferred]
- Arena Alignment Index methodology change on 2026-11-17 (full-session review, multi-lab majority judges). Failure rates rise, so scores before and after that date are not comparable ([[entities/benchmarks/arena-alignment-index]]).
- Arena 3D leaderboard, launched 2026-11-24: there is no HF export yet, so it was recorded as an open question on [[entities/benchmarks/lmarena-webdev]].
- `webdev/webdev` category: its 161 rows are identical to `webdev/overall`. It was recorded on the page and not added as a unit.
- 18 new HF official datasets were filed as `draft` pages under `entities/benchmarks/hf/`. None of their leaderboards has a verified row or a Claude, GPT or Gemini profile model.
  - `candidate` (8): [[entities/benchmarks/hf/physical-engineerings-last-exam]], [[entities/benchmarks/hf/gameatlas]], [[entities/benchmarks/hf/cwe-bench]], [[entities/benchmarks/hf/multiloko]], [[entities/benchmarks/hf/ifbench]], [[entities/benchmarks/hf/parsebench-2]], [[entities/benchmarks/hf/synthdcb]], [[entities/benchmarks/hf/finance-agent]]
  - `excluded` (10): [[entities/benchmarks/hf/iris-safety-evals]], [[entities/benchmarks/hf/longshot-bench]], [[entities/benchmarks/hf/mmi]], [[entities/benchmarks/hf/omnicompass]], [[entities/benchmarks/hf/vdebench]], [[entities/benchmarks/hf/movebench]], [[entities/benchmarks/hf/decision-index]], [[entities/benchmarks/hf/decision-index-vision]], [[entities/benchmarks/hf/asimov-locomotion-bench]], [[entities/benchmarks/hf/safeagents-judge-bench]]

## Core Concepts

- Snapshot drift: a unit list built from a dated snapshot stays complete only until the source changes. Two of the four sources changed within seven weeks.
- Candidate collection: `candidate` units are fetched at refresh. A new source schema can therefore break collection before anything is promoted.

## Entities & Tools

- [[entities/benchmarks/lmarena-agent]] — 12 new candidate index units; one signal archived.
- [[entities/benchmarks/arena-alignment-index]], [[entities/benchmarks/lmarena-webdev]] — methodology and coverage notes.
- The 18 HF pages listed above.

## Contradictions & Open Questions

- Artificial Analysis: `aa_intelligence` is active, and `aa_coding` was archived on 2026-11-01 when AA discontinued the Coding Index ([[entities/benchmarks/artificial-analysis]]). The AA catalog was not re-fetched in this audit because it needs an API key.
- AA's six domain Capability Indexes (Finance & Accounting, Strategy & Ops, Legal, Healthcare & Medical, Engineering, Economics) are filled for about 100 recent models, but they have no units. Adding them needs collector work in `bench_router/data.py`, not only wiki pages.
- For each Agent signal, promotion should choose either the IPS unit or the anchored index unit. Choosing both counts one signal twice.
- The web Steering Index has no separate HF config; `agent_steerability` is the only steering export.
- The `lmarena-agent` page is `reviewed`, so its 2026-12-03 edits compile right away without independent review. The edits were checked against the captures listed below but still need a human read.
- arena.ai's Terms of Use forbid automated extraction from its web pages (recorded on [[entities/benchmarks/arena-alignment-index]]). The two arena.ai pages used here were fetched once each and stored only as bounded excerpts.

## Sources Consulted

- [[_raw/hf/arena-leaderboard-dataset-stats-2026-12-03.json]] — columns and categories for all 26 Arena configs
- [[_raw/web/hf-leaderboard-dataset-README-2026-12-03.md]] — Arena dataset README (config list, schemas)
- [[_raw/_archived/2026-12-03-arena-leaderboard-changelog]] — 2026-11-17/18/24 entries (bounded excerpt)
- [[_raw/_archived/2026-12-03-arena-agent-arena-signals]] — index definitions (bounded excerpt)
- [[_raw/hf/official-2026-12-03.json]] and `_raw/hf/leaderboards/` — HF list and leaderboard API responses
- <https://themodelgap.com/data/benchmarks.json>, <https://themodelgap.com/data/scores.json> — compared live; unchanged in substance, so no new capture was saved
- [[references/sources/hf-official-benchmarks]], [[references/sources/openrouter-benchmarks]], [[references/sources/lmarena-leaderboard-dataset]]
- Related audits: [[synthesis/Research: Anthropic and OpenAI Unreflected Models and Benchmarks (Nov 2026)]], [[synthesis/Research: Google Gemini 4 Lineup and Benchmark Status (Nov 2026)]]
