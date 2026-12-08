# Vendor-guided Routing Policy

The default selection policy for `route`, `explain`, `parallel`, and installed Skills is `vendor-guided` (policy version `8`).
`evaluate` remains factual inquiry without selection.

## Selection Sequence

1. Determine executable profiles using hard constraints.
2. `analysis`: Jev or the native `bench-decider` jointly evaluates unconfirmed facets (`noul`, threshold ≥ 0.8) along with clarity, reasoning requirements, autonomy level, and completion criteria from the task summary and requirements. A child `task` facet with a `parent` whose parent has active postings is also included in facet classification even when the child has no active postings of its own. Task types derived from keywords, code blocks, or file extensions serve as `rule_hints` and can be rejected by semantic analysis. Rejected rules are never reapplied during retrieval. Explicit `task.facets` and structural facts such as language and prompt length are preserved. Ambiguous facets remain unconfirmed. Model names, benchmark scores, and file contents are never included in this request.
3. `guidance`: Sends a single request per vendor with eligible profiles to select one starting point assigned by that vendor's official documentation. Questions match the structure of the vendor guide, and all phrasing consists of verbatim quotes from official vendor pages. Principles from one vendor (e.g. OpenAI's "lightest setting") are never applied to another. OpenAI maps tasks to (model, effort) starting point rows (`guidance:openai`); Anthropic uses a model selection matrix (`state.models`) and per-model effort recommendation rows (`guidance:claude`); Gemini uses model roles (`guidance:gemini:model`) and model-agnostic thinking classes (`guidance:gemini:effort`: lookup/ordinary/advanced). The Gemini classification is mapped by code to the model's default and supported levels. If multiple rows cover the requirements, the verbatim `strategy` of that vendor is followed; if no rows cover the requirements, `__none__` is selected; if information is insufficient, `__unknown__` is selected. The request includes only that vendor's guide, sources, and task analysis—profile IDs, other vendors, and benchmark scores are excluded, so adding profiles or modifying other vendors' guides does not alter existing responses. Models without guidance or profiles with `unknown` effort are marked `provisional` and `guidance_missing` without sending a request.
   - Profiles matching the selected (model, effort) are marked `documented` regardless of harness.
   - Other profiles from the same vendor become `alternative` (`not_guided_starting_point`). If the selected starting point is not registered in configuration, `guided_configuration_not_registered` is flagged. Escalation efforts designated for use only after evaluation also receive `workflow_gain_unverified`.
   - `__none__` marks the entire vendor as `unsuitable`; `__unknown__` marks it as `provisional` (`guidance_fit_unresolved`).
4. Code retrieves reviewed facet evaluations strictly for the remaining candidates. Model selection retrieval is not subject to the top-12 display limit. Category evaluations are never arbitrarily recombined. A `task` facet in the wiki may define one optional `parent` pointing to another existing `task` facet (self-references, unknown values, and parent chains are rejected). When a matched child `task` facet has no active unit postings (missing scores on existing units do not trigger fallback), active units posted under its `parent` are retrieved as fallback rows with `fallback: [{"child": ..., "parent": ...}]` and ordered after exact matches; a unit already matching an exact non-always `task` facet is kept once as an exact match. Inactive units are excluded from the index; units that are incomparable, non-current (`benchmark_not_current`), or only match general facets are recorded in `prefiltered_units` with stated rationale and excluded from semantic checks. Common agent reliability units are preserved as `auxiliary_units`. Missing values and observations per candidate are retained for diagnostic inspection.
5. Exact observations within max_stale sharing an identical measurement protocol are compared using raw values, preserving stale warnings after TTL. Model proxies (including explicitly marked nearest same-vendor measured proxies after a recent refresh check) are compared at the model level only under identical source, cohort, metric version, and protocol. A proxy compared this way must come from the same model at another effort (`proxy.donor_model == proxy.requested_model`); a value borrowed from a different model stays in `observations` for display and diagnostics but never enters `comparison_profiles`, because it would always tie its donor. A unit left with fewer comparable rows follows the usual rule and may be prefiltered as `no_comparable_observations`; the candidate then counts as `task_specific_evaluation_missing` for that unit. Because this changes assessment digests, selections saved from assessments made before the change replay as `stale_assessment`; re-run `evaluate` and select again. If exact coverage is insufficient, exact observations can participate in this broader model comparison without retaining an exact comparison claim. `comparison_profiles` identifies the largest compatible cohort; other candidates remain missing or outside that comparison. `comparisons[unit_id]` keeps the list of winning candidate IDs within `meaningful_gap` (or sharing the best score when no gap is defined), while `comparison_details[unit_id]` records explicit `status` (`separated`, `insufficient_evidence`, or `single_observation`), `gap_defined`, `meaningful_gap`, and `reasons` (for example, explaining when multiple candidates fall within the unit's `meaningful_gap`, share the best observed score, or when no meaningful gap threshold is defined). Percentiles and separate protocols are never combined into rankings. See [freshness policy](../03_ROUTING_AND_DATA_SPEC.md#freshness-and-missing-data).
6. When comparisons pass prefiltering, a single `benchmark` request asks exactly two `choice` questions per unit (no free text): `relevance:<unit>` and `basis:<unit>`. Only brief measurement descriptions, facets per suite (plus a `hierarchy` sentence for parent-fallback units naming the parent and child task values), requirement definitions, rejection reasons, and original requirements are provided; model names, scores, missing profiles, wiki bodies, and provenance payloads are omitted.
   - `relevance:<unit>` selects one of four ordinal directness grades (a project rule stepping down one grade per mismatched dimension — task type, domain, language, input or output shape — or one level up the task hierarchy):
     - `direct`: measures the task's primary requirement in the same kind of work.
     - `one_step_indirect`: differs in one dimension or measures the task's parent type one level up the task hierarchy.
     - `two_steps_indirect`: differs in two of those dimensions.
     - `not_applicable`: measures a different outcome or workflow than the task requires.
   - `basis:<unit>` selects either a matched non-general, non-`agent_signal` requirement facet or one of `__supporting__`, `__unrelated__`, or `__unknown__`.
   - `direct`, `one_step_indirect`, and `two_steps_indirect` are applicable grades and stay in the output as evidence; `not_applicable` units keep their record and stated reason but are not counted as evidence. A `direct` answer on a parent-fallback unit is automatically downgraded to `one_step_indirect` with the parent-hierarchy note prepended to `reason`. A `not_applicable` answer whose `basis` names a matched requirement contradicts itself; it is recorded as `one_step_indirect` with `answered_grade: "not_applicable"` and a note in `reason` (holdout calibration: `eval/results/NOTES-relevance-calibration.md`). Unit comparison results and relevance records are provided to upstream layers without voting or summation. Missing data is never treated as a score of zero.
7. Each assessment computes a reported-only `certainty` summary (`decision.evaluation.certainty`, projected as `evidence.certainty`) with `level` (`high`, `moderate`, `low`, or `very_low`), `reasons` (`[{"code": ..., "detail": ...}]`), and `notes`. Certainty never changes suitability, selection, or recommendation.
   - When at least one unit has an applicable grade, certainty starts at `high` and steps down one level per distinct concern category present, capped at three levels down (`very_low` floor):
     - `no_direct_evidence`: all applicable units were graded indirect.
     - `model_proxy_scope`: an applicable unit compares candidates at `model_proxy` scope.
     - `inconsistent_ordering`: two applicable units sharing at least two compared candidates favor different sole leaders in their shared cohort.
     - `low_trust_grade`: an applicable unit has `trust_grade` `C` or `D`.
     - `imprecise_gap`: an applicable unit has a defined `meaningful_gap` and `comparison_details[unit_id].status == "insufficient_evidence"`.
   - Missing `meaningful_gap` or `trust_grade` metadata on applicable units is recorded in `notes` without reducing the level. Non-current units are excluded earlier by the prefilter (`benchmark_not_current`), so benchmark status is not a certainty reason.
   - Immediate `very_low` cases (single reason, empty `notes`): `all_units_not_applicable` (all graded units were `not_applicable`), `no_comparable_evidence` (no retrieved unit passed prefilters), `no_units_retrieved` (no units were retrieved), `benchmark_stage_skipped` (task specified model+effort, or named the model with one suitable profile remaining), and pending/unavailable `evaluate --format 3` states (`assessment_pending`, `no_eligible_profile`, `assessment_unavailable`).
8. When multiple viable candidates remain, returns `decision_unavailable` (exit code 17) and `upstream_selection_required`. Candidates are never auto-narrowed by `quality`, `balanced`, `cost`, cost estimates, or default/fallback order. Upstream layers make the final choice via `evaluate --format 3` → `select` → `route --selection`. When exactly one viable candidate exists with no unverified conditions, single-candidate auto-routing (selection 5.0) can be used. If all graded units are `not_applicable`, the router abstains from recommendation even in single-candidate cases. Constraints and availability are re-verified immediately prior to dispatch.

`alternative` profiles are excluded from evaluation retrieval, comparison, and automated selection, but upstream layers can explicitly select them via `select --accept-provisional` (the vendor guide's "escalation after evaluation" path). Efforts requiring evaluation retain `workflow_gain: null` and `workflow_gain_unverified` according to `escalation` rows in `guidelines.toml`. The router does not search lower-effort control groups or upgrade suitability based on benchmark superiority. Verifying and accepting improvements in real workflows is the responsibility of the upstream layer. `select --accept-provisional` explicitly accepts unverified conditions but does not resolve them.

Composite scores and cross-vendor effort scales are never synthesized. The decision agent evaluates semantic suitability, and code does not certify the truthfulness of that evaluation.
Resolving ties, benchmark conflicts, and cost-vs-quality trade-offs belongs to upstream policy. Models unlisted in official guides remain candidates flagged with `guidance_missing`. Neither quality nor minimum cost is guaranteed.
The router never alters registered profile execution arguments or synthesizes profiles dynamically.

## CLI and Offline Responses

```bash
python3 -m bench_router.cli route --task task.json --host codex --dry-run
python3 -m bench_router.cli route --task task.json --host codex --decision-response response.json --dry-run
python3 -m bench_router.cli route --task task.json --host codex --decision-response response.json
```

The first command outputs `decision_required` alongside the `decision` packet. Dry-run never invokes network calls or file writes, even if Jev keys are present. `evaluate --format 3` calls Jev when a key is present; add `--offline` to get native packets only.
The host forwards only the current packet's `request` to the native decision agent. The response file contains verified prior stages from `decision.completed` and the new response in sequence:

```json
{
  "stages": [
    {
      "request_digest": "<current decision.request_digest>",
      "provider": "subagent",
      "model": "<model from actual execution metadata>",
      "answers": {"<all question IDs in current stage>": {"type": "choice", "choice": "<allowed option>"}}
    }
  ]
}
```

Repeat the command with `--decision-response` to resolve subsequent stages. `decision.stage` proceeds through `analysis`, `guidance` per vendor (concurrent calls, recorded in vendor ID order), and `benchmark` if required. The initial stage can also be submitted as a single response object. Facet questions in `analysis` use `noul` responses (threshold ≥ 0.8), while `guidance` and `benchmark` questions are `choice` only. Separate facet decisions do not need to be invoked beforehand.

A matching `--host` argument is required. If the executing model differs from the requested model, `decision_unavailable` is returned.
`--decision-response` also accepts stored Jev responses (`provider: "jev"`).
Live `route` can invoke a configured Jev endpoint; if the key is missing or calls fail, it falls back to outputting native packets.
Both `decision_required` and `decision_unavailable` return exit code 17. The router never falls back to legacy selection upon abstention or failure.
If concrete dependencies of a stage change, responses for that stage must be re-acquired. When only the benchmark snapshot changes, task analysis and suitability responses can be reused, but the final selection record is regenerated. When upstream selection is required upon completing stages, invoke `evaluate --format 3` with the same response file to obtain the assessment. The returned `decision` includes reusable `stages` alongside candidate observations and relevance evidence.

## Selection Records and Compatibility

When upstream layers select a profile based on candidate assessment via their own policy, use `evaluate --format 3` → `select` → `route --selection`. Although the CLI format flag is 3, the returned assessment schema is **4.0** and the selection record is **6.0**. Profiles different from default recommendations can be chosen among viable candidates. Provisional (`provisional`) and alternative (`alternative`) profiles must be accepted using `--accept-provisional`; ineligible candidates or constraint failures cannot be bypassed. See [Orchestrator Integration](orchestrator.md#vendor-guided-candidate-assessments-and-upstream-choices). Legacy 2.0 overrides are preserved.

Single-candidate vendor-guided selection records are schema `5.0`, including `decision` within profile/digest/policy/reason. Upstream selections from format 3 assessments are schema `6.0`, adding `accept_provisional` to the same `decision`. Both formats preserve policy version `8` evaluation evidence; 5.0 is locked to the router's single candidate, while 6.0 records external policy selection and rationale. This does not imply quality certification of the external policy itself.
`decision` preserves `inputs`, the original `task`, ordered `stages`, `evaluation`, provider/model, and uncertainty. Each stage preserves request/digest/answers, actual provider/model, reported usage, and elapsed_ms (when present). `evaluation` contains shared unit definitions, sparse observations and missing data per candidate, conditional suitability checks, `comparisons`, `comparison_details`, `comparison_scopes`, `relevance`, and `certainty`.
The final digest binds this entire decision. Stage-level request digests bind only the contents of each request, preventing task analysis from being re-queried due to unrelated snapshot updates.
Historical elapsed time metrics are excluded, but expired evidence or estimates trigger re-evaluation due to freshness changes.
When passing recorded outputs to `route --selection`, output-only `source` annotations are removed.
Schema `2.0` selection records and `--profile` remain supported as explicit manual overrides, emitting warnings to distinguish them from new policy validation.
Schema `6.0` accepts only records produced by `evaluate --format 3` → `select`. Altering only the schema string of legacy records or changing the profile ID of a 5.0 record is rejected.
Historical vendor-guided selection schemas `3.0` and `4.0` are rejected as input. Policy version `1`–`7` selections (including policy-7 records) are rejected as validation errors and cannot be reused; repeat the assessment. Replaying receipts for previously submitted executions retains priority over policy changes.
Replaying existing executions uses stored selections. Identical tasks are never re-dispatched due to new vendor guidelines or decision API outages.

### Relevance Evidence for Upstream Layers

`evidence.relevance[unit_id]` in `evaluate --format 3` and stored `decision.evaluation.relevance` provide identical evidence. Example:

```json
{"grade": "direct", "basis": "task:repo_coding",
 "task_requirement": "Resolve an issue in an existing repository with a code patch",
 "reason": "The unit was graded direct for the selected task requirement.",
 "matched_facets": ["task:repo_coding"], "comparison_scope": "exact_profile",
 "source_page": "entities/benchmarks/swe-bench-verified-exact.md", "request_digest": "<benchmark request digest>"}
```

When a unit is retrieved through a parent `task` facet, its record also includes `fallback: [{"child": "...", "parent": "..."}]`, and any `direct` grade is downgraded to `one_step_indirect` with the parent-hierarchy note prepended to `reason`. The original request is referenced in `decision.task`, measurement suite descriptions in `evidence.units[unit_id].desc`, separation status in `evidence.comparison_details[unit_id]`, assessment-wide concerns in `evidence.certainty` (`decision.evaluation.certainty`), and empirical measurement conditions in candidate `observations[unit_id]`. Descriptions are connected as structured evidence rather than re-synthesized per unit; there is no numeric relevance score, acceptance flag, or separate relevance-value map. Upstream layers can apply independent agent/model allocation policies by inspecting directness grades, `comparison_details`, `certainty`, `not_applicable` reasons, auxiliary reliability, and proxy scopes. Decision contents reflect semantic assertions by evaluators, not execution success proofs. Tampered evidence fails digest or dispatch replay verification.

## Parallel Execution

`parallel --decision-response responses.json` accepts a map of member label → response object (e.g. `t1-1`).
When multiple viable candidates remain, this pathway also requires upstream selection. To allocate multiple models, generate selection 6.0 records from completed assessments and pass them via `selections` in group 2.0. Fan-out is never automatically completed using fallback profiles.
Task analysis and suitability evaluations are reused within the plan via request digests. Suitability is independent of fan-out order; subsequent selections exclude previously chosen profiles from evaluation retrieval and final comparison. Prior responses for each member are retained to resolve next packets. Caches persist only for the duration of the plan invocation without writing to disk. Stage records for each selection preserve original usage; summing fan-out records directly must not be interpreted as actual billing consumption.
Worktrees, group files, and workers are never created before all selections complete.
Upon launching execution, selections and group inputs are saved to `plan.json`. Re-running the same group recovers these selections and existing receipts.
Modified group inputs constitute conflicts, and stale selections for unexecuted members are rejected during holistic pre-validation.
`selections` in group 2.0 is an ordered list of execution instances, allowing repeated profiles. Repeated entries retain separate labels, worktrees, and receipts, counting towards limits of 8 tasks per group and 16 items per group. Member `rounds` preserve `delivery_state` and `reassignment`; uncertain or incomplete runs follow `collect_first` before reassignment.

## Guidelines Maintenance

`bench_router/guidelines.toml` contains version-pinned policy data extracted from official reference documents in the wiki.
Entries follow the verbatim format of vendor documentation. `start` contains task → (model, effort) starting point rows; Gemini contains model roles (`model`: including defaults and supported levels) and model-agnostic `effort_class`; `escalation` contains efforts designated strictly for post-evaluation use. Each vendor entry records revision, `strategy`, official URL, wiki path, and research date.
Model IDs are never matched via prefixes or fuzzy names. Other efforts for models present in the guide become `alternative`; models missing from the guide or `unknown` efforts become `guidance_missing`.
This represents a curated list of reviewed task-level recommendations, not an exhaustive inventory of supported efforts.
Guideline file versions and contents are updated and reviewed together; runtime web queries or automated promotion of draft wiki pages are never performed.
Because guidelines are bundled within the package, Skills installed via copy operate identically without the wiki folder.

## Prompt Guidance for the Selected Model

`bench-router prompt-guidance --profile <ID>` (or `--model <MODEL_ID>`) outputs verbatim official prompt guidance that the vendor's page states for the selected model; rows name their models explicitly, so a guide never reaches sibling models it does not cover. It runs offline without writing files.
Items consist of `topic`, verbatim `when` (the context of the advice), recommended prompt `text` (if provided), and provenance (`url`, wiki reference note, verbatim capture). Models absent from the guide return `prompt_guidance: null`, and guided models no prompting page covers return empty `items`; both carry a `prompt_guidance_missing` warning.
The router never alters prompts or rewrites prompts passed to `route`. Formulating improvements and presenting them to users is decided by upstream layers. Because vendor advice can conflict (e.g. adding vs. stripping instructions), only items from the selected model's vendor are shown, and applying them requires task-specific judgment.
These items reside in `[[vendor.*.prompt_guidance]]` in `guidelines.toml` and do not affect selections, digests, or hashes. `when` and `text` must match verbatim captures in `wiki/_raw/_archived/`, verified by unit tests. The effectiveness of guides is not verified by this project; reported numbers reflect vendor self-reported results.

## Concurrent vendor guidance

After analysis, independent vendor packets are issued together. Live Jev calls run in a bounded standard-library thread pool. Native handoff exposes all unresolved packets in `decision.requests`; the host launches one cheap `bench-decider` per packet concurrently and sends only that vendor request. The first packet remains mirrored in `decision_request` for older callers. Append all replies to `decision.completed` in the response envelope; guidance replies may arrive in any order and are canonicalized by vendor ID. A failed vendor does not discard successful siblings, which remain in `completed`; only missing packets are retried. Request digests, provider/model validation and per-call usage remain separate. No combined cross-vendor prompt is used.
