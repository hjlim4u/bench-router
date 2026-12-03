# Policy-8 grade calibration on the holdout (2026-12-03, wiki todo t8)

Gold labels are an unreviewed Claude draft, which the user accepted for this run. This measures semantic relevance on fixed candidate units, not retrieval, profile selection or real-task success. Script: `eval/relevance_calibration.py`; results: `results/relevance-policy8-calibration/`.

## Correction to the policy-8 comparison

`eval/relevance.py` graded every retrieved unit. Production sends only `evaluation["comparisons"]` to the decider, and units with an `agent_signal` facet are set aside before that (`agent_reliability_only`). 75 of the 120 pairs in `NOTES-relevance-policy8.md` were such units. The fair sample is the 45 task-specific pairs, not 120.

## Finding (even half, 15 cases, existing responses)

In 8 of the 11 `not_applicable` answers, the decider named a matched requirement as the `basis`, for example `task:math` or `domain:legal_government`. Every gain-2 unit that policy 8 dropped was one of these. Treating such answers as `one_step_indirect` is consistent with "keep indirect evidence, labelled" (synthesis step 4).

## Validation (odd half, 15 new cases, 15 Jev calls)

The adoption rule was fixed before the run: adopt if recall rises and precision falls by no more than 0.02.

| Keep a unit when | Kept | Precision | Recall | Gain-2 recall | Gold-0 rejected |
|---|---:|---:|---:|---:|---:|
| always | 47 | 0.723 | 1.000 | 1.000 | 0/13 |
| grade applicable (policy 8 before) | 40 | 0.750 | 0.882 | 0.941 | 3/13 |
| grade applicable or requirement basis (adopted) | 45 | 0.733 | 0.971 | 1.000 | 1/13 |
| requirement basis | 39 | 0.744 | 0.853 | 1.000 | 3/13 |

On the even half the same rules give 34, 42 and 37 kept units; precision 0.794, 0.833 and 0.865; recall 0.730, 0.946 and 0.865.

Reading:

- The rule holds on new cases: recall +0.09 and gain-2 recall 1.0, at a precision cost of 0.017.
- No rule clearly beats keeping every gradable unit on precision: 0.75 against 0.72 on the odd half. With this decider, grades still separate relevant from irrelevant units only weakly, and the rule moves policy 8 closer to keeping everything.
- The decider used an indirect grade once in 47 answers (odd half) and never in the even half. The ordinal middle of the scale remains mostly unused.
- Jev `jev-1.13.0`; 21,543 input and 6,246 output tokens for the 15 calls.

Caveat found during wiki todo t9:
- The draft labels predate `arena:agent_capability/code`, which became active in #34. They score it 0 on `h_hard1`, `h_arith` and `h_long`, where the decider graded it `direct`.
- Scored as gain 2, the odd half gives precision 0.825 → 0.800 and recall 0.892 → 0.973 for policy 8 → grade_or_basis.
- The precision cost is then 0.025, just past the 0.02 criterion. Whether the rule stays is to be decided on the human labels collected for t9.

Implemented in `bench_router/decision.py` (`relevance_records`, `answered_grade`), test `test_p0` v167. Human labels (synthesis step 2) and a different decider model were not tried.
