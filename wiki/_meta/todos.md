---
title: Todo Index
category: _meta
tags: [meta/todos]
sources: [conversation]
created: 2026-12-30
updated: 2026-12-30
generated_by: obsidian-wiki memory todo
---

# Todo Index

*Open threads carried between sessions. Written by `obsidian-wiki memory todo`;
safe to edit by hand — the table round-trips. An open item untouched for
30 days is reported stale rather than silently kept alive.*

| ID | Status | Thread | Origin | Created | Touched |
|---|---|---|---|---|---|
| t1 | done | Open design question: define representative quality evaluations and exact CLI model/effort mappings before adopting vendor-guided routing. | projects/bench-router/synthesis/vendor-guided-routing-proposal.md | 2026-10-19 | 2026-12-04 |
| t4 | done | Decide whether to accept the router/orchestration boundary; if so, allow repeated profiles in group 2.0 and document the candidate-pool and uncertainty-code contract | projects/bench-router/synthesis/router-orchestrator-boundary.md | 2026-10-22 | 2026-12-04 |
| t5 | done | Wire vendor-CLI quota probes (agy /usage groups, Claude weekly_scoped + extra_usage for Fable, Codex rateLimitsByLimitId) into herdr.probe_profiles? | synthesis/research-per-model-quota-codeburn-replacement.md | 2026-11-08 | 2026-12-04 |
| t6 | done | bench-router herdr-tui interactive: send tell with --wait --until working, and settle idle/done only when completion_seq is present (review findings 1-2, stage 2 still uncommitted) | bench-router | 2026-11-09 | 2026-11-09 |
| t7 | done | Decide promotion of Arena agent index units (anchored index vs IPS signal, not both) and review the 18 draft HF pages from the 2026-12-03 coverage audit | synthesis/Research: Benchmark Wiki Coverage Audit (Dec 2026).md | 2026-12-02 | 2026-12-03 |
| t8 | done | Decide whether to adopt the GRADE-style directness/certainty mapping; calibrate grades on labelled task-unit pairs and fix lang ru/script tagging | synthesis/Research: Task-to-Benchmark Evidence Mapping.md | 2026-12-03 | 2026-12-03 |
| t9 | done | Check the holdout gold labels (eval/retrieval_cases_holdout.json) against human labels; policy-8 grades barely beat keeping every gradable unit and the decider rarely uses indirect grades | synthesis/Research: Task-to-Benchmark Evidence Mapping.md | 2026-12-03 | 2026-12-03 |
| t10 | done | Holdout gold labels (eval/retrieval_cases_holdout.json) lack three units added after the draft (arena:agent_capability/code, mg:deepswe/default, terminal_proxy) and no human has reviewed them; a second Claude pass agreed at weighted kappa 0.54 (0.70 without those units), see eval/results/NOTES-relevance-calibration.md | synthesis/Research: Task-to-Benchmark Evidence Mapping.md | 2026-12-03 | 2026-12-03 |
| t11 | done | Have a human review the dev and holdout gold labels (eval/retrieval_cases*.json); both label passes are by Claude, and one disputed pair (hard_prompts_english on h_swit1) decides whether the requirement-basis rule meets its 0.02 precision criterion | synthesis/Research: Task-to-Benchmark Evidence Mapping.md | 2026-12-03 | 2026-12-04 |
| t12 | done | bench-router: decide whether to bump claude-agent-acp pin 0.117.1 -> 0.120.1 and re-verify ACP profiles | _raw/2026-12-30-acp-runner-profile-check.md | 2026-12-30 | 2026-12-30 |
| t2 | dropped | Define representative task families and matched single-agent versus multi-agent workflow evaluations before enabling automatic pattern selection. | projects/bench-router/synthesis/multi-agent-pattern-selection.md | 2026-10-22 | 2026-12-04 |
| t3 | dropped | Record benchmark uncertainty (stderr/CI) so the near-tie threshold that triggers collaboration reflects measurement noise. | projects/bench-router/synthesis/multi-agent-pattern-selection.md | 2026-10-22 | 2026-12-04 |
