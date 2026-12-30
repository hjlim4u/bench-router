---
title: >-
  Profile catalog refresh: what discovery and merge leave wrong
category: projects
tags: [model-selection, operations]
summary: >-
  Refresh AA prices before discovering profiles. A merge keeps old cost tiers, leaves new Claude/agy context sizes at 0, and enables Codex's unguided persistent effort.
project: bench-router
tier: supporting
base_confidence: 0.42
provenance:
  extracted: 0.88
  inferred: 0.12
  ambiguous: 0.0
lifecycle: draft
lifecycle_changed: 2026-12-30
valid_from: 2026-12-30
created: 2026-12-30T13:36:12Z
updated: 2026-12-30T13:36:12Z
sources:
  - "bench-router session (2026-12-30)"
relationships:
  - target: "[[concepts/model-effort-selection]]"
    type: related_to
snapshots:
  - "[[_raw/_archived/2026-12-30-profile-catalog-refresh-gotchas|2026-12-30-profile-catalog-refresh-gotchas]]"
---

# Profile catalog refresh: what discovery and merge leave wrong

## Context

`bench-router profiles discover --merge` adds the model and effort profiles that the local agent CLIs offer and an existing `profiles.toml` lacks. In existing profiles it changes only Codex `context_tokens`. The findings below come from bringing a user file from early December 2026 up to the 2026-12-23 catalog.

## Finding

### Cost tiers are never corrected

Discovery derives `cost_tier` from the cached Artificial Analysis output price and writes `high` when the model has no price. A merge does not revisit that value after a price appears. In this case 41 profiles were still `high` although their models were cheaper. ^[_raw/_archived/2026-12-30-profile-catalog-refresh-gotchas.md:29]

| Model | Old tier | Tier from current price |
|---|---|---|
| Haiku 5.5, GPT-6 Luna | `high` | `low` |
| Sonnet 5.5, GPT-6.1 Terra | `high` | `medium` |

A task that sets `max_cost_tier` to `low` or `medium` would leave these models out. ^[inferred]

New profiles have the same problem when the price cache is old: Sonnet 5.6 and Gemini Helium came out as `high` before a refresh and as `medium` after it.

### New Claude and agy profiles have no context size

The Claude and agy CLIs report no context window. A merge can reuse a value only from a profile of the same model, so a new model gets `context_tokens = 0`, which means unknown.

### Codex `persistent` effort can win comparisons without guidance

The Codex catalog lists `persistent` for GPT-6.3 Astra, and discovery adds it as an enabled profile. The effort is not in `routing.EFFORT_ORDER`, so the profile becomes a provisional candidate with `guidance_missing`, outside the OpenAI guidance group. It then borrowed the model's Max score and was the listed winner of two Arena text comparisons in an offline `evaluate` with no decision answers. After it was disabled, the same `evaluate` no longer listed it as a winner.

## Procedure

1. Back up `profiles.toml`.
2. Run `bench-router refresh`, so that current prices are cached.
3. Run `bench-router profiles discover --merge`.
4. Run `profiles discover` against an empty `--config-dir`. Compare `cost_tier` by kind, model and effort, and correct the older profiles.
5. Copy `context_tokens` from `bench_router/defaults/profiles.toml` for the same kind and model. Models without a bundled profile stay at `0`; here these were Opus 5.5, Sonnet 5.5 and Fable 5.1.
6. Set `enabled = false` on `codex-gpt-6-3-astra-persistent`. Later merges skip existing IDs, so it stays off. `refresh` still lists it under `ambiguous`.
7. Run `refresh` again and check in `status` that `config_matches` is true.

## Open Questions

- Should discovery skip efforts that are not in `EFFORT_ORDER`? The router code was not changed.

## Related

- [[projects/bench-router/bench-router]]
- [[concepts/model-effort-selection]]
- [[synthesis/Research: OpenAI GPT-6.3 Astra]]
- [[entities/benchmarks/artificial-analysis]]

## Sources

- [[_raw/_archived/2026-12-30-profile-catalog-refresh-gotchas]]
