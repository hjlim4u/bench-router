---
title: "ACP runner: checking that profiles really dispatch"
category: skills
tags:
  - topic/bench-router
  - topic/acp
  - model-selection
summary: "Handshake success does not prove ACP profiles run: pinned claude-agent-acp 0.117.1 offers no effort for Claude 5.6."
tier: supporting
related: []
extends: null
contradicts: null
superseded_by: null
capture_source: claude-session
project: "bench-router"
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-30
provenance:
  extracted: 0.9
  inferred: 0.1
sources:
  - "bench-router session (2026-12-30)"
---

# ACP runner: checking that profiles really dispatch

Checked on one WSL2 machine with agy 1.6.6, Claude Code 2.1.358 and codex-cli 0.180.0. The profile checks below send no
prompt; only the post-bump smoke run did.

## Handshake success is not profile success

**Behavior:** `initialize` and `session/new` succeeded for all three agents (`eval/acp_probe.py`), but 15 of 35
`claude` profiles failed at `session/set_config_option`. `agy` 21/21 and `codex` 52/52 were accepted.

**Workaround / Pattern:** Open a session with `bench_router.acp.Rpc` and `acp._open`, then set each enabled profile's
`herdr.model_effort` value and the headless mode through `session/set_config_option`. This costs no model tokens.

**Confirmed by:** A live run of that check against `~/.config/bench-router/profiles.toml`, then a fresh session per
model for the Claude failures.

## Pinned Claude adapter does not know Claude 5.6

**Behavior:** With `claude-agent-acp@0.117.1`, setting `claude-opus-5-6` or `claude-sonnet-5-6` succeeds, but the
returned options have no `effort`, so the host raises `agent offers no thought_level option`. In that version the
`opus` and `sonnet` aliases are 5.5.

**Explanation:** In 0.120.1 the aliases are Opus 5.6 and Sonnet 5.6, both ids map to them, and an effort option is
returned. The pin in `bench_router/acp.py` (`AGENTS`) was moved to 0.120.1 later the same day.

**Confirmed by:** `claude` profiles accepted went from 20/35 to 30/35 (the other 5 are `fable-5-1`, which the bump does not change), 462 tests passed, and a
`--runner acp` run of `claude-sonnet-5-6-low` completed `route`, `resume` + `tell` and `--fork-from`.

## An ACP `Internal error` hides its cause

**Behavior:** A refused setting reads only `Internal error`, because `acp.Rpc` drops `error.data`.

**Workaround / Pattern:** Read `error.data.details` in the raw JSON-RPC response.

## `auto` does not pick ACP where Herdr and Shepherdr are installed

**Behavior:** `--runner auto` resolves to `herdr` when the Shepherdr task and core CLIs are on PATH.

**Workaround / Pattern:** Use `bench-router --runner acp ...` or `BENCH_ROUTER_RUNNER=acp`.
