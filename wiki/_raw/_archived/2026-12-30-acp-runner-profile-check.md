---
title: "ACP runner: checking that profiles really dispatch"
category: skills
tags:
  - topic/bench-router
  - topic/acp
  - model-selection
summary: "An ACP handshake does not prove profiles run; bench-router acp-check sets each profile's model and effort without a prompt. Adapters run at @latest."
tier: supporting
related: []
extends: null
contradicts: null
superseded_by: null
capture_source: claude-session
project: "bench-router"
base_confidence: 0.85
lifecycle: draft
lifecycle_changed: 2026-12-30
provenance:
  extracted: 0.9
  inferred: 0.1
sources:
  - "bench-router session (2026-12-30)"
---

# ACP runner: checking that profiles really dispatch

State after PRs #81 and #82 of bench-router, merged on 2026-12-30. Checked on one WSL2 machine with agy 1.6.6,
Claude Code 2.1.358 and codex-cli 0.180.0.

## Handshake success is not profile success

**Behavior:** `initialize` and `session/new` can succeed while `session/set_config_option` refuses profiles. With
`claude-agent-acp@0.117.1` all three agents passed the handshake, yet `claude-opus-5-6` and `claude-sonnet-5-6` returned
no `effort` option (`agent offers no thought_level option`), because that version's `opus` and `sonnet` aliases are 5.5.

**Workaround / Pattern:** `bench-router acp-check` opens one session per model and applies every enabled profile's model,
effort and mode as a headless run would. It sends no prompt, lists each refusal with the adapter's reason and exits 16
when any is refused. It leaves empty sessions in each agent's history, and it does not check CodexBar.

**Confirmed by:** A live run took 27 s: `agy` 21/21, `codex` 52/52, `claude` 30/35 (the other 5 are `fable-5-1`).
Pointed at 0.117.1 it also reported the 10 Claude 5.6 refusals.

## Adapters run at `@latest`, with a per-host override

**Behavior:** The runner starts `claude-agent-acp@latest` and `codex-acp@latest`, so a new release is picked up without
review, runs with the user's login and can change behavior. The CodexBar installer also takes the latest release.

**Workaround / Pattern:** `BENCH_ROUTER_ACP_CLAUDE`, `BENCH_ROUTER_ACP_CODEX` and `BENCH_ROUTER_CODEXBAR` replace the
command. Set them in the environment, or for one host as `KEY=VALUE` lines in `~/.config/bench-router/env`. The process
environment wins. A project's `.env` is never read for them, because the repository under work would then choose a
program that runs with the user's login. `resume` keeps the command the run started with.

**Confirmed by:** Unit tests of the overrides and the precedence; 466 tests passed on the merged `main`.

## An ACP `Internal error` carries its reason in `error.data`

**Behavior:** Adapters answer a refused setting with `Internal error` and put the reason in `error.data.details`.
`acp.Rpc` used to drop it; it now appends it to the error message.

**Confirmed by:** `acp-check` output showed the reason for each refusal.

## `auto` does not pick ACP where Herdr and Shepherdr are installed

**Behavior:** `--runner auto` resolves to `herdr` when the Shepherdr task and core CLIs are on PATH.

**Workaround / Pattern:** Use `bench-router --runner acp ...` or `BENCH_ROUTER_RUNNER=acp`.
