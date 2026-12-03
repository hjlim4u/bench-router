# Holdout Semantic Relevance Comparison (Policy 7 vs Policy 8)

Gold labels are an unreviewed Claude draft. This measures semantic relevance on fixed candidate units, not retrieval, profile selection quality or real-task success.

- Provider / model: `jev` / `jev-1.13.0`
- Index wiki hash: `49972c1ab0a6`
- Cases (15): h_if1, h_if3, h_hard2, h_swit2, h_alt, h_fr, h_zh, h_ru, h_data, h_html, h_sci, h_legal, h_vd, h_cu, h_doc

| Policy | Cases complete | Calls | Mean retained units | P@12 | R@12 within candidates | Gain-2 R@12 | nDCG@12 | Full-gold recall | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Policy 7: cutoff + basis | 15 | 15 | 0.00 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 24672 | 11186 |
| Policy 8: directness | 15 | 15 | 6.00 | 0.746 | 0.743 | 0.769 | 0.588 | 0.677 | 41292 | 15722 |
| Difference | +0 | +0 | +6.00 | +0.746 | +0.743 | +0.769 | +0.588 | +0.677 | +16620 | +4536 |

## Counts by Policy 8 Grade and Gold Gain

| Grade | Gain 0 | Gain 1 | Gain 2 | Total |
|---|---:|---:|---:|---:|
| direct | 7 | 73 | 10 | 90 |
| one_step_indirect | 0 | 0 | 0 | 0 |
| two_steps_indirect | 0 | 0 | 0 | 0 |
| not_applicable | 1 | 25 | 4 | 30 |

## Counts by Policy 7 Decision and Gold Gain

| Decision | Gain 0 | Gain 1 | Gain 2 | Total |
|---|---:|---:|---:|---:|
| accepted | 0 | 0 | 0 | 0 |
| rejected | 8 | 98 | 14 | 120 |

## Gold Units Missing from Candidate Lists (13 total, 1 gain-2)

- `h_hard2`: `arena:text_style_control/expert` (gain 1), `mg:livebench/default` (gain 1)
- `h_swit2`: `arena:text_style_control/overall` (gain 1)
- `h_fr`: `arena:text_style_control/creative_writing` (gain 1), `arena:text_style_control/overall` (gain 1)
- `h_ru`: `aa_coding` (gain 2), `aa_intelligence` (gain 1), `arena:text_style_control/industry_software_and_it_services` (gain 1), `arena:text_style_control/overall` (gain 1), `mg:livebench/default` (gain 1)
- `h_data`: `mg:livebench/default` (gain 1)
- `h_html`: `aa_coding` (gain 1), `arena:text_style_control/coding` (gain 1)

## Failures (0)

- None
