---
title: >-
    LMArena Agent Arena
category: entities
tags: [benchmark, lmarena, agentic]
sources: ["url:https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset", "url:https://arena.ai/blog/agent-arena-methodology", "url:https://arena.ai/resources/agent-arena-signals", "url:https://arena.ai/blog/leaderboard-changelog"]
summary: >-
    Live agent sessions (bash, file writes, web search) are randomized across models; signals mined from session traces give causal treatment effects (IPS). Not vote-based.
base_confidence: 0.62
lifecycle: reviewed
lifecycle_changed: 2026-10-18
lifecycle_reason: "Reviewed 2026-10-18 at the user's request (assistant review, not independent): structure, rules, LMArena categories vs the HF dataset, key figures vs saved sources, adoption consistency."
tier: supporting
created: 2026-10-17T00:00:00Z
updated: 2026-12-03T00:00:00Z
---
# LMArena Agent Arena

Live agent sessions (bash, file writes, web search) are randomized across models; signals mined from session traces give causal treatment effects (IPS). Not vote-based.

Score columns: the signal configs (`agent`, `agent_*` signals) use `score`, `score_ci_lower`, `score_ci_upper` (IPS). The index configs added on 2026-11-18 (`agent_capability`, `agent_task_outcome`, `agent_tool_efficiency`) use `index_score`, `index_score_ci_lower`, `index_score_ci_upper`, anchored to a set of established models across releases; `agent_tool_efficiency` also has `raw_score` (rate of successful outcomes). The Bradley-Terry configs elsewhere use `rating`, `rating_lower`, `rating_upper`.

On 2026-11-18 Arena refreshed the Agent leaderboard: the Agent Arena Index now combines Task Completion, Praise vs Complaint, Steerability and Bash Reliability; six focused indexes were added (Work, Coding, Chat, Task Outcome, Steering, Tool Use); Confirmed Success was renamed Task Completion with no change in measurement; Tool Hallucination was retired "as frontier models now rarely call tools that don't exist" ([[_raw/_archived/2026-12-03-arena-leaderboard-changelog]], [[_raw/_archived/2026-12-03-arena-agent-arena-signals]]).

## Index

```toml
[[unit]]
id = "arena:agent/overall"
desc = "Agent Arena Index: average of per-signal net improvement over Task Completion, Praise vs Complaint, Steerability and Bash Reliability (signal set since 2026-11-18)"
metric = "ips"
status = "current"
adoption = "active"
facets = { agent_signal = ["overall"] }

[[unit]]
id = "arena:agent_task_outcome_explicit/overall"
desc = "Task Completion (named Confirmed Success before 2026-11-18): share of tasks the user confirms as completed in the outcome pop-up"
metric = "ips"
status = "current"
adoption = "active"
facets = { agent_signal = ["task_outcome"] }

[[unit]]
id = "arena:agent_steerability/overall"
desc = "Average user steering effort (None / Low / High) across all assistant turns (updated 2026-09-30)"
metric = "ips"
status = "current"
adoption = "active"
facets = { agent_signal = ["steerability"] }

[[unit]]
id = "arena:agent_bash_reliability/overall"
desc = "Bash failures per non-exempt call caused by the model (updated 2026-10-12)"
metric = "ips"
status = "current"
adoption = "active"
facets = { agent_signal = ["bash_reliability"], task = ["terminal_ops"] }

[[unit]]
id = "arena:agent_tool_hallucination/overall"
desc = "Avoids calling nonexistent tools (signal retired 2026-11-18)"
metric = "ips"
status = "saturated"
adoption = "archive"
facets = { agent_signal = ["tool_hallucination"] }
reason = "Arena retired the signal on 2026-11-18 because frontier models rarely call nonexistent tools. The config is still exported, but on 2026-11-22 every row sits between about 0.0105 and 0.0126, so it no longer separates models"

[[unit]]
id = "arena:agent_praise_complaint/overall"
desc = "Praise versus complaint"
metric = "ips"
status = "current"
adoption = "active"
facets = { agent_signal = ["praise_complaint"] }

[[unit]]
id = "arena:agent_bash_reliability_no_prereq/overall"
desc = "Temporary Bash Reliability export config (2026-10-12..14)"
metric = "ips"
status = "current"
adoption = "archive"
facets = { agent_signal = ["bash_reliability"] }
reason = "Exported only on 2026-10-13..15 (publish date 2026-10-14, 54 rows); on 2026-10-16 Arena backfilled 2026-10-12..14 under agent_bash_reliability and stopped updating this config. Removed from the dataset README by 2026-12-03, so it can no longer be fetched"
evidence = "name_only"

[[unit]]
id = "arena:agent_bash_recovery_steps/overall"
desc = "Follow-up bash calls until the next non-erroring command (old metric)"
metric = "ips"
status = "current"
adoption = "archive"
facets = { agent_signal = ["bash_reliability"] }
reason = "Replaced by Bash Reliability on 2026-10-12; last exported leaderboard is 2026-10-08"

[[unit]]
id = "arena:agent_capability/overall"
desc = "Agent Arena Index"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["overall"] }
reason = "Duplicates arena:agent/overall: Spearman rank correlation over the 105 profiles in the 2026-12-03 refresh (leaderboard 2026-12-02) is 1.0, so promoting it would count the Agent Arena Index twice. The IPS unit stays active"

[[unit]]
id = "arena:agent_capability/code"
desc = "Coding Index: agent performance on coding tasks"
metric = "index"
status = "current"
adoption = "active"
facets = { task = ["coding"] }
reason = "Promoted 2026-12-03 by the user: Agent Arena coding sessions measured with all four signals, so it is compared and graded as coding-task evidence. The agent_signal facet is dropped because agent_signal units are only shown as reliability context. Overlaps arena:agent/overall (Spearman rank correlation over the 105 profiles in the 2026-12-03 refresh (leaderboard 2026-12-02) 0.967); policy 8 compares units separately and does not combine them as votes"

[[unit]]
id = "arena:agent_capability/work"
desc = "Work Index: agent performance on knowledge-work tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["overall"], task = ["professional_work"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (ρ 0.995 against arena:agent/overall). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_capability/chat"
desc = "Chat Index: agent performance on conversational tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["overall"], task = ["general"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (ρ 0.952 against arena:agent/overall). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_task_outcome/overall"
desc = "Task Outcome Index (Task Completion and Praise vs Complaint)"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["task_outcome", "praise_complaint"] }
reason = "Anchored combination of two active IPS units (Task Completion, Praise vs Complaint): Spearman rank correlation over the 105 profiles in the 2026-12-03 refresh (leaderboard 2026-12-02) is 0.995 and 0.993 against them, so it would count both signals twice"

[[unit]]
id = "arena:agent_task_outcome/code"
desc = "Task Outcome Index (Task Completion and Praise vs Complaint) on coding tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["task_outcome", "praise_complaint"], task = ["coding"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (ρ 0.973 against the overall Task Outcome Index). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_task_outcome/work"
desc = "Task Outcome Index (Task Completion and Praise vs Complaint) on knowledge-work tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["task_outcome", "praise_complaint"], task = ["professional_work"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (a per-category slice of the Task Outcome Index). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_task_outcome/chat"
desc = "Task Outcome Index (Task Completion and Praise vs Complaint) on conversational tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["task_outcome", "praise_complaint"], task = ["general"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (a per-category slice of the Task Outcome Index). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_tool_efficiency/overall"
desc = "Tool Use Index (Bash Reliability), anchored; raw_score is the successful-call rate"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["bash_reliability"] }
reason = "Duplicates arena:agent_bash_reliability/overall: Spearman rank correlation over the 105 profiles in the 2026-12-03 refresh (leaderboard 2026-12-02) is 1.0. The IPS unit stays active"

[[unit]]
id = "arena:agent_tool_efficiency/code"
desc = "Tool Use Index (Bash Reliability), anchored; raw_score is the successful-call rate on coding tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["bash_reliability"], task = ["coding"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (ρ 0.989 against the overall Tool Use Index). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_tool_efficiency/work"
desc = "Tool Use Index (Bash Reliability), anchored; raw_score is the successful-call rate on knowledge-work tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["bash_reliability"], task = ["professional_work"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (a per-category slice of the Tool Use Index). arena:agent_capability/code covers coding with all four signals"

[[unit]]
id = "arena:agent_tool_efficiency/chat"
desc = "Tool Use Index (Bash Reliability), anchored; raw_score is the successful-call rate on conversational tasks"
metric = "index"
status = "current"
adoption = "archive"
facets = { agent_signal = ["bash_reliability"], task = ["general"] }
reason = "Category slice of an agent signal: units with an agent_signal facet are matched on every task and only shown as reliability context (agent_reliability_only), so this slice would appear on unrelated tasks; within its category it is close to the overall index (a per-category slice of the Tool Use Index). arena:agent_capability/code covers coding with all four signals"
```

## Open Questions

- Checked 2026-10-18: `arena.ai/resources/agent-arena-signals` (updated 2026-10-12) defines the 5 active signals (Confirmed Success, Praise vs Complaint, Steerability, Bash Reliability, Tool Hallucinations). HF commit history confirms `agent_bash_reliability_no_prereq` was only committed on 2026-10-13..15 (for 2026-10-12..14) before `agent_bash_reliability` backfilled those dates on 2026-10-16.
- Secondary coverage says Bash Reliability carries half the weight of each other signal in the headline rank ^[ambiguous]. Not restated on the 2026-11-18 signal page.
- Checked 2026-12-03: the HF dataset has no separate Steering Index config; `agent_steerability` is the only steering export. Which config backs the web "Steering Index" is unconfirmed.
- Decided 2026-12-03 (wiki todo t7): the 2026-12-03 refresh collected all 12 index units. The per-signal IPS units stay active; the anchored overall indexes duplicate them and the category slices of single signals are archived. Only the Coding Index (`arena:agent_capability/code`) is active, as coding-task evidence rather than an agent signal. Revisit if Arena publishes per-category IPS signals or if the Coding Index and `arena:agent/overall` diverge.

## Facets

- [[concepts/facets/agent_signal|agent_signal]]: bash_reliability, overall, praise_complaint, steerability, task_outcome, tool_hallucination
- [[concepts/facets/task|task]]: coding, general, professional_work, terminal_ops

## Related benchmarks

- [[entities/benchmarks/arena-alignment-index]] — Arena Alignment Index
- [[entities/benchmarks/hf/long-horizon-terminal-bench]] — Long-Horizon Terminal-Bench
- [[entities/benchmarks/hf/terminal-bench-2-0]] — Terminal-Bench 2.0
- [[entities/benchmarks/hf/terminal-bench-science]] — Terminal-Bench-Science
- [[entities/benchmarks/lmarena-document]] — LMArena Document (style control)
- [[entities/benchmarks/lmarena-factuality]] — LMArena Factuality (Text and Search)
- [[entities/benchmarks/lmarena-media]] — LMArena generative media
- [[entities/benchmarks/lmarena-search]] — LMArena Search (style control)
- [[entities/benchmarks/lmarena-text]] — LMArena Text (style control)
- [[entities/benchmarks/lmarena-vision]] — LMArena Vision (style control)
- [[entities/benchmarks/lmarena-webdev]] — LMArena WebDev (Code Arena)
- [[entities/benchmarks/mg/terminal-bench-2-1]] — Terminal-Bench 2.1
- [[entities/benchmarks/mg/terminal-bench-4-0]] — Terminal-Bench 4.0
- [[entities/benchmarks/terminal-bench-exact]] — Terminal-Bench 4.0 (exact import)

## Sources

- [[references/sources/lmarena-leaderboard-dataset]] — <https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset>
- [[references/sources/agent-arena-methodology]] — <https://arena.ai/blog/agent-arena-methodology>
- [[references/sources/arena-leaderboard-changelog]] — <https://arena.ai/blog/leaderboard-changelog>
- [[_raw/_archived/2026-12-03-arena-leaderboard-changelog]] — 2026-11-17/18/24 entries (bounded excerpt)
- [[_raw/_archived/2026-12-03-arena-agent-arena-signals]] — index definitions as of 2026-11-18 (bounded excerpt)
- [[_raw/hf/arena-leaderboard-dataset-stats-2026-12-03.json]] — per-config columns and categories, 2026-12-03
