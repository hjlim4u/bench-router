# Holdout relevance comparison: policy 7 vs policy 8 (2026-12-03)

Gold labels are an unreviewed Claude draft. This measures semantic relevance on fixed candidate units, not retrieval, profile selection quality or real-task success.

- Sample: 15 of the 30 holdout cases (every second case), 120 candidate units, the same list for both policies. Decider: Jev `jev-1.13.0`.
- Calls: 45. The planned 30 (`relevance-policy8-run1/`) plus 15 policy-8 calls after a fix (`relevance-policy8/`), approved by the user. Policy-7 responses are reused; its request digests did not change.

## Run 1: defect found

Policy 8 graded all 120 units `direct`. The grade options had no descriptions, and the decider ranks `choice` options by their descriptions. Fixed in `bench_router/decision.py` (`GRADES`), with a test in `test_p0.py` v148.

## Run 2 (after the fix)

| Policy | Mean retained | P@12 | R@12 | Gain-2 R@12 | nDCG@12 | Full-gold recall |
|---|---:|---:|---:|---:|---:|---:|
| 7: score >= 0.8 and primary basis | 0.00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 8: grade other than not_applicable | 6.00 | 0.746 | 0.743 | 0.769 | 0.588 | 0.677 |

Reading:

- Policy 7 accepted nothing: the decider gave 24 units a score of 0.8 or higher, but picked a supporting, unknown or unrelated basis for them. This matches live assessments on this branch's tasks, where no unit was accepted.
- Policy 8 keeps evidence, but it does not discriminate well. 112 of 120 candidates have gold gain 1 or 2, so keeping everything would score higher. Policy 8 dropped 4 of 14 gain-2 units and kept 7 of 8 gain-0 units.
- The decider never chose `one_step_indirect` or `two_steps_indirect` (90 direct, 30 not applicable), so the ordinal middle of the scale is unused with this decider.
- Policy 8 used 41,292 input and 15,722 output tokens against 24,672 and 11,186 for policy 7, mainly because of the longer option descriptions.

No threshold or wording was tuned on these results, and no further run was made.

Correction (2026-12-03): 75 of the 120 pairs were agent-signal units, which production never sends to the decider. See `NOTES-relevance-calibration.md` for the 45 task-specific pairs and a validated follow-up.
