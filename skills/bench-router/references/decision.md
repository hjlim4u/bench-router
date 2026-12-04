# Vendor-guided decision provider

Use the host Orchestrator's native subagent tool for fallback. This helper does not launch a worker or delegate the coding task.

## Provider selection

- `TYPESAFE_API_KEY` (or `JEV_API_KEY`) present: `bench-router-decide` calls the official Jev endpoint. `JEV_MODEL` overrides the pinned default `jev-1.13.0`. Keys stay in the environment; never include them in task files, prompts, or output. Besides real environment variables, `bench-router-decide` and `refresh` read `JEV_API_KEY`, `TYPESAFE_API_KEY`, `JEV_MODEL`, `BENCH_ROUTER_DECISION_MODEL` and `ARTIFICIAL_ANALYSIS_API_KEY` from `./.env` in the working directory, then `~/.config/bench-router/env`; the process environment wins, and other variables in `.env` are ignored. Copy `.env.example` to `.env`, keep `.env` out of git (`chmod 600`), and carry it to each device through a secret manager or by hand.
- No key, or Jev fails: the helper returns `status: subagent_required` with a bounded decision request. Invoke one native subagent with that request, without inherited conversation history, file writes, tools, or further delegation. It must only return typed answers.
- Pass `--host antigravity`, `--host codex`, or `--host claude` on helper calls. Fallback packets identify the native `bench-decider` and its explicit model, the `model` of the agent definition below. `BENCH_ROUTER_DECISION_MODEL` overrides that model; apply the override with the host's per-invocation model selector when supported. If neither a named agent nor an explicit native model selector can honor it, report `decision_unavailable`. Do not inherit a more expensive parent model or silently execute a legacy automatic choice. Omitting `--host` retains the generic `cheapest_available` policy for other hosts; that value is a policy, not automatic price discovery.
- Respect host restrictions on subagents. A `subagent_required` packet is a handoff, not evidence that a subagent ran. No API key needs to be installed for fallback.

| Current host | Native agent definition (repository root) | Bundled copy (this skill) |
|---|---|---|
| Antigravity | `.agents/agents/bench-decider.md` | `references/agents/antigravity.md` |
| Codex | `.codex/agents/bench-decider.toml` | `references/agents/codex.toml` |
| Claude Code | `.claude/agents/bench-decider.md` | `references/agents/claude.md` |

Invoke the named agent through the current host's native subagent tool, supplying the helper's `request` as its entire task. Codex model overrides require a fresh context (`fork_turns="none"` where supported); do not fork the parent's full conversation. For Claude Code, explicitly select the packet's model at invocation so a host-wide default cannot change it. Antigravity's agent definition fixes the `flash` tier. Confirm the actual model in host execution metadata; if the host substitutes a different model, report `decision_unavailable` rather than treating the requested model as the one used.

The repository definitions are project-scoped. When using the installed Skill from another workspace and `bench-decider` is not discovered, read the matching bundled copy under this skill's `references/agents/` and invoke an equivalent fresh native subagent with its explicit model and instructions. Antigravity can use `define_subagent`; Codex and Claude Code can use their per-invocation model selector. If unsupported, stop at `decision_unavailable`. Do not create a separate CLI process, worktree, or recursively delegated Router task for this short decision.

## Decision flow

Before the initial assessment, check source health with `status`; use `evaluate --preflight --refresh --format 3 --task TASK.json --host HOST` when a source check is needed. Inspect the refresh report to distinguish collection failure from successful collection with an absent/null metric. Never add `--refresh` to response replay; retain `--preflight` so known unavailable profiles are excluded before decisions. All-excluded assessments stop without a decider. Keep the same global runner for assessment and dispatch; external runners own availability. Offline selection-only requests omit `--preflight`. Policy 8 preserves last-good observations until max_stale, explicitly labels nearest same-vendor measured proxies (they need a recent source check, keep donor model/effort, scope and stale markers, and do not prove the requested profile's quality), exposes participating profiles (inspect `comparison_profiles` rather than assuming every candidate participated) and `comparison_details` per compatible comparison, grades benchmark relevance on a four-way directness scale, reports assessment `certainty`, and supports one-level `parent` fallback on `task` facets. Task priority and interactive guide conditions remain visible to the guidance decision. The guidance stage exposes independent packets for every eligible vendor in `decision.requests`; run them concurrently, with one native subagent per packet and isolated vendor context.

1. Create a task with its original requirements and any explicit facets from `wiki facets` (which also lists child `task` facets backed by a parent task's active units). Request `evaluate --preflight --format 3 --task TASK.json --host HOST`. The shared router batches semantic facets (`noul`, threshold ≥ 0.8) and workload analysis itself; do not call a separate facet pass first. Keyword, code-fence and extension task tags are tentative `rule_hints`: reject them when they do not describe the requested work. Rejected rules do not reappear in retrieval. Analysis sees task requirements and known facets, without model IDs, benchmark scores or file bodies. Preserve uncertain facets as unresolved.
2. Resolve `analysis` and `benchmark` from `decision.request`. For guidance, resolve every packet in `decision.requests` concurrently with the host's parallel tool mechanism, one native agent per packet; forward only its `request`, verify the requested model, and echo its own `request_digest`. Jev calls run concurrently in the router. Stages are `analysis`, then one `guidance` request for each vendor represented by the eligible profiles (executed concurrently and recorded in vendor ID order), then one batched `benchmark` review whenever comparable task evidence survives the prefilter. A guidance request contains only that vendor's dated guide, quoted verbatim from its own pages in its own shape, and official sources, with no profile IDs; never apply one vendor's rules to another. Choose the one starting point the guide assigns to the requirements (`guidance:<vendor>`, a model+effort row); for Gemini choose the model role and the workload class, which code maps to that model's level. Follow that vendor's own strategy text when several rows cover the requirements, `__none__` when none does, `__unknown__` when information is insufficient. Profiles matching the chosen model+effort are `documented`; the vendor's other profiles are `alternative`; models without guidance need no request and stay `provisional` with `guidance_missing`. In the `benchmark` stage, answer exactly two `choice` questions per unit (no free text): `relevance:<unit>` (`direct`, `one_step_indirect`, `two_steps_indirect`, or `not_applicable` — a project rule stepping down once per mismatched dimension or one level up the task hierarchy) and `basis:<unit>` (a matched non-general, non-`agent_signal` requirement facet or `__supporting__`, `__unrelated__`, `__unknown__`). Applicable grades (`direct`, `one_step_indirect`, `two_steps_indirect`) stay in the output and count as evidence; `not_applicable` keeps its record with its reason but is not evidence. Parent-fallback units carry a `hierarchy` sentence in the request and are recorded at most `one_step_indirect` even if graded `direct`. The router reports per-unit results without votes or aggregation. Alternatives are not searched, compared or auto-selected; evaluation-gated (`escalation`) efforts also carry `workflow_gain_unverified`. The caller owns workflow validation and explicit acceptance.
3. Save `{"stages": [<entries from decision.completed>, <all newly completed responses>]}`. Completed entries may drop their `request` field: the router regenerates each request and checks its `request_digest` ([Read outputs from files](#read-outputs-from-files) builds the file). Then rerun the same evaluate command with `--decision-response RESPONSE.json` while status is `decision_required`. Each new response must echo its own request_digest and include every current question. Attach provider and actual model from host metadata. Never edit predecessor records or invent the next request; restart assessment if changed availability invalidates a reply. If the host cannot honor the requested model, return decision_unavailable.
4. The router retrieves evidence only for remaining candidates and reviewed facets, without the evidence table's display cap. When a matched child `task` facet has no active postings (missing scores do not trigger fallback), units posted under its `parent` `task` facet are retrieved with `fallback` metadata and ordered after exact matches. `prefiltered_units` records noncurrent (`benchmark_not_current`), noncomparable, or generic-only evidence before grading; `auxiliary_units` retains common agent reliability without task-quality votes. All observations and missing data remain available for diagnostics. The compact benchmark request groups definitions by suite and omits model names, scores, missing profiles, and provenance payloads. Exact and model-proxy observations have separate comparison scopes; unrelated cohorts and percentiles cannot decide a winner. `comparison_details[unit]` records `separated`, `insufficient_evidence` (candidates within `meaningful_gap` (or sharing the best score when no gap is defined)), or `single_observation` with explicit `reasons`, while `comparisons[unit]` keeps the winning candidate list unchanged. Missing measurements cause explicit uncertainty, not a model call to guess scores.
A task `profile_filter` narrows this flow before it starts: its `include`/`exclude` vendor, model and effort lists are eligibility constraints (`filtered_by_task:*`; a model without guidance has no vendor and fails any vendor rule). One included model and one included effort with a single eligible profile record a stage-free `user_specified` decision. An included model restricts guidance to that model's rows, and the benchmark review is skipped once one suitable profile remains.

5. Policy 8 automatically selects only a sole suitable (`documented` or `provisional`) profile without pending conditions (abstaining if all graded units are `not_applicable`). With multiple suitable profiles, `route` returns `decision_unavailable` (exit 17), `selected: null` and `upstream_selection_required`. Reuse the completed response file with `evaluate --format 3`, choose a profile in the caller, and continue with `select` and `route` as in SKILL.md step 2 (`--accept-provisional` for a `provisional` or `alternative` profile). Policy-7 and older records are rejected as validation errors and require reassessment for new execution; existing receipts are recovered first. Changed snapshots can reuse valid semantic responses while generating a new final record.
6. Fanout reuses analysis and guidance stages within the plan; picked profiles are removed from evidence retrieval and comparison. Unknown guidance remains provisional. Confidence is not measured success. Report the selected profile, evidence scope, unresolved conditions and recorded usage; reused stages are not additional provider calls.

Native response envelope (the caller attaches model metadata):

```json
{"request_digest": "<copied from decision packet>", "provider": "subagent", "model": "<actual host model>",
 "answers": {"<each supplied question ID>": {"type": "choice", "choice": "<supplied option>"}}}
```

The caller applies `quality`, `balanced` or `cost` preferences using the reported evidence and estimates. The router does not choose among suitable profiles using cost tiers, default/fallback order or ID. Effort names are not shared vendor units. Unknown prices are not zero; missing guidance does not inherit from a similar model. Only registered model/effort combinations execute.

Request example (both backends use the same shape):

```json
{"state": "Implement a React dashboard with routing and shared state.",
 "questions": {"webdev_react": {
   "type": "noul",
   "instructions": "Does the requested deliverable require a multi-file React web application, including component structure or shared state?"
 }}}
```

For standalone bounded questions, `bench-router-decide` retains the generic typed-answer interface. Routing stages and selection records come from the common CLI policy. Persist full evidence locally and give the parent the choice, provenance and unresolved issues. The same policy serves standalone CLI, copied Skill and parallel fanout.

Upstream allocation can inspect `evaluate --format 3` → `evidence.relevance[unit]`: ordinal `grade` (`direct`, `one_step_indirect`, `two_steps_indirect`, `not_applicable`), selected `basis`, `task_requirement`, short `reason`, matched facets, comparison scope, source page, benchmark request digest, optional `fallback` (for parent-task fallback units), and optional `answered_grade` (`not_applicable` answered with a matched requirement as basis, recorded as `one_step_indirect`). `evidence.comparison_details[unit]` reports `separated`, `insufficient_evidence` (inside `meaningful_gap` (or sharing the best score when no gap is defined)), or `single_observation` with `reasons`. `evidence.certainty` (projected from `decision.evaluation.certainty`) reports `level` (`high|moderate|low|very_low`), `reasons`, and `notes`: starting at `high`, it steps down one level per concern category (`no_direct_evidence`, `model_proxy_scope`, `inconsistent_ordering`, `low_trust_grade` for C/D, `imprecise_gap` for `insufficient_evidence` inside a defined `meaningful_gap`), capped at three levels down; missing `meaningful_gap` or `trust_grade` metadata goes in `notes`, non-current units are prefiltered before grading rather than lowering certainty, and unavailable/empty cases report `very_low` directly (`all_units_not_applicable`, `no_comparable_evidence`, `no_units_retrieved`, `benchmark_stage_skipped`, `assessment_pending`, `no_eligible_profile`, `assessment_unavailable`). Certainty is reported only and never changes suitability, selection, or recommendation. The original task and shared unit descriptions remain in `decision.task` and `evidence.units`; per-candidate observations supply the measured conditions. `not_applicable` and auxiliary evidence remain visible. These are bounded evaluator judgments, not verified task success. All fields are replayed and digest-bound when an upstream policy selects a model using selection 6.0 (from assessment schema 4.0).

Official Jev request/response reference: <https://docs.typesafe.ai/api>. Model IDs and prices: <https://docs.typesafe.ai/models>.

Guidance replies may arrive in any order. Partial replies retain successful siblings, and only missing vendor packets are requested again. Never merge vendor requests into one model prompt. Analysis and benchmark stages put their one packet in `decision` itself (`decision.request`, also `decision_request`). For guidance those two fields repeat the first packet for older callers; read `decision.requests` to run them in parallel. Each recorded stage retains its own actual provider/model, usage and elapsed time.

Live `preflight` observations are separate from decision inputs and digests. Use the reported reserve/credit exclusions before requesting judgments; read remaining percentages, reset times, source, account-binding status, and advisory pace warnings without treating them as benchmark scores. Do not copy account credentials or raw provider error text into a response.

## Read outputs from files

With a full profile set, a pending `evaluate` prints about 100 KB, and a final assessment, `select` and `route` print a few hundred KB each, mostly the same decision repeated. Keep that out of the conversation: redirect each command to a file and print only what the current step needs. Python is used below because the router already requires it.

- Redirect every call, e.g. `bench-router evaluate --preflight --format 3 --task TASK.json --host HOST > eval.json; echo "exit=$?"`. Exit 17 (`decision_required`, `decision_unavailable`) and 11 are results, not failures: do not chain with `&&` or `set -e`.
- While `status` is `decision_required`, write each pending request to its own file and print only its metadata. Guidance packets are in `decision.requests`; analysis and benchmark have one packet in `decision` itself. Send each request file's content as that subagent's whole task.

  ```bash
  python3 - eval.json <<'EOF'
  import json, sys
  out = json.load(open(sys.argv[1])); d = out["decision"]
  print(out["status"])
  for i, p in enumerate(d.get("requests") or ([d] if "request" in d else [])):
      json.dump(p["request"], open(f"request-{i}.json", "w"), ensure_ascii=False)
      print(i, p["stage"], p["request_digest"], p["model"])
  EOF
  ```

- Append each reply envelope as one line to `replies.jsonl`, then build the response file. Completed entries drop `request`; the router regenerates it and checks the digest.

  ```bash
  python3 - eval.json replies.jsonl > response.json <<'EOF'
  import json, sys
  done = [{k: v for k, v in s.items() if k != "request"} for s in json.load(open(sys.argv[1]))["decision"]["completed"]]
  new = [json.loads(line) for line in open(sys.argv[2]) if line.strip()]
  print(json.dumps({"stages": done + new}, ensure_ascii=False))
  EOF
  ```

  Start `replies.jsonl` empty for each stage; earlier stages come back through `decision.completed`.
- When `status` is `ok`, print what the choice needs and look up a candidate's `observations` or `missing` only when you need them:

  ```bash
  python3 - eval.json <<'EOF'
  import json, sys
  a = json.load(open(sys.argv[1])); ok = [c for c in a["candidates"] if c["eligible"]]
  print(json.dumps({"status": a["status"], "recommendation": a["recommendation"],
      "certainty": a["evidence"]["certainty"], "comparison_details": a["evidence"]["comparison_details"],
      "warnings": [w["code"] for w in a["warnings"]],
      "preflight": {c["profile"]: (a.get("preflight") or {}).get(c["profile"]) for c in ok},
      "candidates": [{"profile": c["profile"], "suitability": c["suitability"].get("status"),
                      "diagnostics": c["diagnostics"]} for c in ok]}, ensure_ascii=False, indent=1))
  EOF
  ```

- Pass the whole `eval.json` to `select ... > select.json`, then save the whole `selection` object without printing it: `python3 -c 'import json; json.dump(json.load(open("select.json"))["selection"], open("selection.json", "w"))'`. Never trim it: `route` replays and digest-checks the embedded decision.
- From `route` (or `collect`) output read `status`, `run_id`, `receipt_cwd`, `result_path`, `task_outcome`, the warning codes and, for the external runner, `invocation`.
