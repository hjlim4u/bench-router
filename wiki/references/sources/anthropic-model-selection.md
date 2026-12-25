---
title: >-
  Anthropic model-selection strategies
category: references
tags: [source, agentic, coding]
sources: ["url:https://platform.claude.com/docs/en/about-claude/models/choosing-a-model"]
created: 2026-10-19T01:52:29Z
updated: 2026-12-23T02:46:30Z
as_of: 2026-12-23
summary: >-
  Anthropic model selection including Opus and Sonnet 5.6, Fable 5.2, and historical recommendations.
provenance:
  extracted: 0.95
  inferred: 0.05
  ambiguous: 0.0
base_confidence: 0.42
lifecycle: draft
lifecycle_changed: 2026-10-19
tier: supporting
snapshots:
  - "[[_raw/_archived/2026-10-19-anthropic-model-selection|2026-10-19-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-10-24-anthropic-model-selection|2026-10-24-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-11-13-anthropic-model-selection|2026-11-13-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-11-26-anthropic-model-selection|2026-11-26-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-12-17-anthropic-model-selection|2026-12-17-anthropic-model-selection]]"
  - "[[_raw/_archived/2026-12-23-anthropic-model-selection|2026-12-23-anthropic-model-selection]]"
---

# Anthropic model-selection strategies

The official guide, checked on 2026-10-24, weighs capabilities, speed, cost, and effort. Quotations below are verbatim.

Historical 2026-10-24 quotation:

> Tuning effort is often a better lever than switching models. On Claude Fable 5.1, Claude Opus 5, and Claude Sonnet 5.5, start with the default (`high`) and adjust up or down based on your evals. On Claude Opus 5.5 and Claude Haiku 5.5 the default is `medium`; start there and adjust the same way.


## Current guidance — checked 2026-12-23

Anthropic now recommends Opus 5.6 as the starting point for most workloads and capability-first evaluation. Sonnet 5.6 is the option for well-scoped coding and agent work; Fable 5.2 remains the higher-capability option when evaluations at xhigh or max fall short. Earlier sections below describe historical captures. ^[extracted]

## Historical model selection matrix — 2026-10-24

> Most workloads start with Claude Opus 5.5.

| When you need... | Consider starting with... | Example use cases |
|---|---|---|
| The highest available capability | Claude Fable 5.1 | Agent sessions that run for hours, multistep deep research, analysis carried through to a finished document, spreadsheet, or deck |
| Complex agentic coding and enterprise work | Claude Opus 5.5 | Multihour autonomous coding agents, large-scale refactoring, complex systems engineering, vision-heavy workflows, computer use |
| Speed and capability for everyday coding, agent, and enterprise workloads | Claude Sonnet 5.5 | Code generation, data analysis, content creation, visual understanding, agentic tool use |
| The lowest latency and price | Claude Haiku 5.5 | Real-time applications, high-volume intelligent processing, cost-sensitive deployments needing strong reasoning, subagent tasks |

## Historical starting strategies — 2026-10-24

**Efficiency-first.**

> For many applications, starting with a faster, more cost-effective model such as Claude Haiku 5.5 can be the optimal approach

> Upgrade only if necessary for specific capability gaps.

Best for: Initial prototyping and development; Applications with tight latency requirements; Cost-sensitive implementations; High-volume, straightforward tasks.

**Capability-first.**

> For complex tasks where intelligence and advanced capabilities are paramount, you might want to start capability-first: implement with the strongest starting point for your task, then optimize to more efficient models later

> Implement with Claude Opus 5.5.

> If your evals at `xhigh` or `max` effort still fall short on demanding reasoning or long-horizon agentic work, move to Claude Fable 5.1.

Best for: Complex reasoning tasks; Scientific or mathematical applications; Tasks requiring nuanced understanding; Applications where accuracy outweighs cost considerations; Advanced coding and high-autonomy agentic work.

## Evaluation principle

Use actual prompts and data to compare correctness, output quality, edge cases, and cost. The guide also describes combining inexpensive workers with stronger advisors or orchestrators.

## Limits

The matrix is a starting recommendation dated 2026-10-24. Account access, model identifiers, supported effort, and task performance require separate checks. No cross-vendor ranking follows from these roles.

## Related

- [[references/sources/anthropic-effort]]
- [[synthesis/vendor-guided-model-selection]]
- [[concepts/facets/agent_signal]]

## Historical guidance — checked 2026-12-17

The 2026-12-17 capture (`_raw/_archived/2026-12-17-anthropic-model-selection.md`) differs from 2026-11-26 in one matrix row only. The Claude Sonnet 5.5 row now reads, verbatim: ^[extracted]

| When you need... | Consider starting with... | Example use cases |
|---|---|---|
| Speed and capability for well-scoped coding, agent, and enterprise workloads | Claude Sonnet 5.5 | Bug fixes, targeted code generation, data analysis, content creation, visual understanding, agentic tool use |

It replaces "everyday coding, agent, and enterprise workloads" and the example list that started with "Code generation". "Most workloads start with Claude Opus 5.5" and the Fable 5.2, Opus 5.5 and Haiku 5.5 rows are unchanged. ^[extracted] The 2026-12-17 routing revision quoted that row; the current matrix now names Sonnet 5.6. ^[inferred]

## Historical guidance — checked 2026-11-26

Official Anthropic docs (`models/overview.md` and `models/choosing-a-model.md`) confirm the active lineup remains **Claude Fable 5.2** ($8/$40 per 1M tokens, public flagship; `high` default), **Claude Mythos 5.2** (restricted Cyber/Life Sciences verification access), **Claude Opus 5.5** ($4/$20, recommended default starting point for most workloads; `medium` default), **Claude Sonnet 5.5** ($2/$10; `high` default), and **Claude Haiku 5.5** ($0.10/$0.50; `medium` default). All share a 1M-token context window, 128K max output, and June 2026 knowledge cutoff. No Claude 5.6 or Fable 5.3 has been officially released (community stealth-routing rumors only). ^[extracted]

## Historical guidance — checked 2026-11-13

The current highest-capability entry is Claude Fable 5.2, replacing Fable 5.1 in the current selection matrix. Most workloads still start with Opus 5.5. Capability-first starts with Opus 5.5 and considers Fable 5.2 when evaluations at xhigh or max fall short on demanding reasoning or long-horizon agentic work. Fable 5.2 defaults to high; Opus 5.5 and Haiku 5.5 default to medium. Mythos 5.2 has the same capabilities but restricted organizational access; it is not a general availability substitute. The older Fable 5.1 matrix below is historical.

Related: [[concepts/model-effort-selection]], [[synthesis/vendor-guided-model-selection]].

## Sources

- [[_raw/_archived/2026-10-24-anthropic-model-selection]] — verbatim excerpts of the matrix, strategies and effort criterion.
- [[_raw/_archived/2026-10-19-anthropic-model-selection]] — earlier bounded excerpt and canonical origin.

- [[_raw/_archived/2026-11-13-anthropic-model-selection]] — 2026-11-13 capture; extraction limitations are recorded in its frontmatter.
- [[_raw/_archived/2026-11-26-anthropic-model-selection]] — 2026-11-26 full Markdown capture confirming Fable 5.2 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5 lineup.
- [[_raw/_archived/2026-12-17-anthropic-model-selection]] — 2026-12-17 full Markdown capture; only the Sonnet 5.5 row changed.

- [[_raw/_archived/2026-12-23-anthropic-model-selection]] — complete 2026-12-23 guide capture.
