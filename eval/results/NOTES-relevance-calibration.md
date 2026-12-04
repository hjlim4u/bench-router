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

## Second label pass (2026-12-03, wiki todo t9)

The user asked Claude to label the pairs in place of a human. Claude labelled the 92 gradable pairs again from the task summary, the prompt and the unit description, and fixed the labels before comparing them with the draft or the decider answers. Both passes are by Claude, so this measures how stable the labels are, not whether a human agrees. Labels and the rules applied: `eval/retrieval_cases_holdout_relabel.json`. Scores: `python3 eval/relevance_calibration.py relabel`, `results/relevance-policy8-calibration/scores-relabel.json`.

Agreement with the draft (linear-weighted kappa):

| Pairs | Exact | Weighted kappa | Relevant-or-not kappa |
|---|---:|---:|---:|
| all 92 | 0.739 | 0.539 | 0.537 |
| 85, units the draft could label | 0.800 | 0.697 | 0.750 |

Where the passes differ (24 pairs):

- 7 pairs are units added after the draft was written: `arena:agent_capability/code`, `mg:deepswe/default` and `terminal_proxy`. The draft lists none of them, so they count as 0. The second pass gives each 1 or 2. This is a gap in the draft, not a judgement.
- 5 pairs are `hard_prompts_english` on `h_swit1`, `h_term`, `h_sci`, `h_legal` and `h_long`: draft 0, second pass 1. The passes draw the line for a hard prompt differently.
- 12 pairs are draft 2, second pass 1: seven industry units, Hard Prompts on `h_hard1`, vision overall on `h_alt` and Terminal-Bench on `h_pl`. These change gain-2 recall only, not precision or recall.
- The second pass gives 0 to nine pairs, and the draft gives 0 to all nine.

The adoption rule on the odd half (47 pairs), under three label sets:

| Labels | Policy 8, precision / recall | Grade or requirement basis, precision / recall | Keep all, precision | Precision cost |
|---|---:|---:|---:|---:|
| draft | 0.750 / 0.882 | 0.733 / 0.971 | 0.723 | 0.017 |
| draft, second pass for the three added units | 0.900 / 0.900 | 0.867 / 0.975 | 0.851 | 0.033 |
| second pass | 0.950 / 0.884 | 0.933 / 0.977 | 0.915 | 0.017 |

Reading:

- The recall gain holds under every label set: +0.075 to +0.093. On the even half under the second pass, precision is 0.853 → 0.881 and recall 0.725 → 0.925.
- The precision cost is 0.017 or 0.033, and one pair decides which. The rule keeps five more units on the odd half. Three are relevant under both passes, `hard_prompts_english` on `h_none` is irrelevant under both, and `hard_prompts_english` on `h_swit1` is disputed. Among 45 kept units one pair is 0.02 of precision, so this sample cannot resolve a 0.02 criterion.
- Decision: the rule stays. The criterion is met on the second pass, which the user chose as the labels to decide on, and the recall gain does not depend on the label set.
- Grades still add little. Under the second pass, keeping every gradable unit gives precision 0.915 (odd) and 0.889 (even), against 0.950 and 0.853 for policy 8.

Open: a human has still not reviewed the labels.

## Draft gap filled (2026-12-03, wiki todo t10)

The gold files predate units promoted on 2026-11-01 and later, so 30 gradable pairs had no label and counted as irrelevant. They now carry labels:

- **Holdout** (`retrieval_cases_holdout.json`): 8 pairs, taken from the second pass. `arena:agent_capability/code` on `h_ru`, which the sheet did not have, is 2.
- **Dev set** (`retrieval_cases.json`): 22 pairs.
  - `arena:agent_capability/code`: 2 on coding agent tasks, 1 on `hard_react`.
  - `mg:deepswe/default`: 2 on repository tasks.
  - `terminal_proxy`: 2 on terminal tasks, 0 on the essay `hard_ci`.
  - `mg:agents-last-exam/default`: 1 on the two memo and plan tasks, because ALE measures end-to-end tool work.
  - `mg:arc-agi-2/max`: 2 on the grid task, 1 on the sequence task.

The draft labels now match the second row of the adoption table above (precision cost 0.033), so `scores.json` reports `adopt_grade_or_basis: false`. The second pass still reports true. One pair separates the two: `hard_prompts_english` on `h_swit1`, which is 0 in the draft and 1 in the second pass. The rule stays, as decided above.

Agreement with the draft is now weighted kappa 0.726 and exact 0.815 on all 92 pairs. 17 pairs differ, all of them a 1 against a 0 or a 2.

Implemented in `bench_router/decision.py` (`relevance_records`, `answered_grade`), test `test_p0` v167. Human labels (synthesis step 2) and a different decider model were not tried.

## User verdict on the deciding pair (2026-12-04, wiki todo t11)

The user judged `arena:text_style_control/hard_prompts_english` on `h_swit1` as 1 (reference), the same as the second pass. The holdout gold now carries that label.

On the draft labels, the odd half then gives:

| Rule | Precision | Recall |
|---|---:|---:|
| policy 8 | 0.900 | 0.878 |
| grade_or_basis | 0.889 | 0.976 |

- **Result:** the precision cost is 0.011 and recall rises, so `scores.json` reports `adopt_grade_or_basis: true` on both label sets.
- **Decision:** the requirement-basis rule from #35 stays, and its criterion is now met without a disputed pair.
- **Agreement between the two label passes:** weighted kappa 0.739 and exact agreement 0.826, with 16 pairs differing.
- **Not reviewed:** a human has reviewed only this one pair; every other label is by Claude.
