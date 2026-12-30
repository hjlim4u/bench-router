---
title: "Profile catalog refresh: what `profiles discover --merge` leaves wrong"
category: skills
tags:
  - topic/bench-router
  - model-selection
summary: "Refresh AA prices before discovering profiles; --merge never corrects an old cost_tier or an unknown Claude/agy context size, and it enables Codex's persistent effort."
tier: supporting
related: []
extends: null
contradicts: null
superseded_by: null
capture_source: claude-session
project: "bench-router"
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-12-30
provenance:
  extracted: 0.85
  inferred: 0.15
sources:
  - "bench-router session (2026-12-30)"
---

Found while bringing a user `profiles.toml` from early December up to date with the 2026-12-23 catalog.

## `cost_tier` stays at the value from first discovery

**Problem:** 41 existing profiles had `cost_tier = "high"` although their models were cheaper. Examples: Haiku 5.5 and GPT-6 Luna should be `low`; Sonnet 5.5 and GPT-6.1 Terra should be `medium`.

**Root cause:** Discovery takes the tier from the cached AA output price and writes `high` when there is no price. `--merge` changes only Codex `context_tokens` in existing profiles, so the tier is not corrected once AA has a price. ^[inferred] A task with `max_cost_tier` set to `low` or `medium` would leave these models out.

**Fix:** Run `bench-router refresh` first, then `profiles discover --merge`. With the stale price cache, the new Sonnet 5.6 and Gemini Helium profiles came out as `high`; after the refresh they came out as `medium`. For existing profiles, run `profiles discover` against an empty `--config-dir` and compare `cost_tier` by (kind, model, effort). Run `refresh` again after any edit so that `config_matches` is true.

**Confirmed by:** the fresh discovery and `bench_router/defaults/profiles.toml` gave the same tier for every bundled model.

## Claude and agy profiles are added with `context_tokens = 0`

**Behavior:** The Claude and agy CLIs report no context window. A merge reuses a value only if the same model already has one in the file, so new models get `0` (unknown).

**Workaround / Pattern:** Copy the value from the bundled defaults for the same kind and model. Opus 5.5, Sonnet 5.5 and Fable 5.1 are not in the defaults and stay at `0`.

## Codex `persistent` effort can win comparisons without guidance

**Behavior:** The Codex catalog lists `persistent` ("Keep working on long-running tasks") for GPT-6.3 Astra, so discovery adds an enabled profile. In an offline `evaluate` with no decision answers, it was the listed winner of two Arena text comparisons.

**Explanation:** `persistent` is not in `routing.EFFORT_ORDER`. The profile is therefore a provisional candidate with `guidance_missing`, outside the vendor's group, and its Arena score came from the Max row.

**Workaround / Pattern:** Set `enabled = false` on `codex-gpt-6-3-astra-persistent`. A later merge skips existing IDs, so it stays off. `refresh` still lists it under `ambiguous`.

**Confirmed by:** after disabling it, the same `evaluate` no longer listed it as a winner.

**Notes:** The router code was not changed. Whether discovery should skip efforts outside `EFFORT_ORDER` is open.
