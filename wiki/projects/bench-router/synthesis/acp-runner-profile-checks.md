---
title: >-
  ACP runner: a handshake does not prove that profiles run
category: projects
tags: [model-selection, operations]
summary: >-
  Check ACP profiles with bench-router acp-check: a handshake can pass while model or effort is refused. Adapters run at @latest and a host can override them.
project: bench-router
tier: supporting
base_confidence: 0.42
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
lifecycle: draft
lifecycle_changed: 2026-12-30
valid_from: 2026-12-30
created: 2026-12-30T14:46:10Z
updated: 2026-12-30T14:46:10Z
sources:
  - "bench-router session (2026-12-30)"
relationships:
  - target: "[[projects/bench-router/synthesis/profile-catalog-refresh-gotchas]]"
    type: related_to
snapshots:
  - "[[_raw/_archived/2026-12-30-acp-runner-profile-check|2026-12-30-acp-runner-profile-check]]"
---

# ACP runner: a handshake does not prove that profiles run

## Context

The `acp` runner starts an Agent Client Protocol agent for a profile's kind (`agy acp`, or the Claude or Codex adapter through `npx`) and sets the profile's model and effort as session config options. These findings come from checking one WSL2 host and describe bench-router after its PRs #81 and #82, merged on 2026-12-30.

## Finding

### A successful handshake can hide refused profiles

`initialize` and `session/new` can succeed while `session/set_config_option` refuses a profile. With `claude-agent-acp@0.117.1` all three agents passed the handshake, but `claude-opus-5-6` and `claude-sonnet-5-6` returned no `effort` option, because that version's `opus` and `sonnet` aliases are 5.5. ^[_raw/_archived/2026-12-30-acp-runner-profile-check.md:34-35]

`bench-router acp-check` opens one session per model and applies every enabled profile's model, effort and mode as a headless run would. It sends no prompt, lists each refusal with the adapter's reason and exits 16 when any is refused. It leaves empty sessions in each agent's history and does not check CodexBar. ^[_raw/_archived/2026-12-30-acp-runner-profile-check.md:37-39]

A live run took 27 s: `agy` 21/21, `codex` 52/52 and `claude` 30/35, where the other 5 were `fable-5-1`. Pointed at 0.117.1 it also reported the 10 Claude 5.6 refusals. ^[_raw/_archived/2026-12-30-acp-runner-profile-check.md:41-42]

### Adapters run at their latest release

The runner starts `claude-agent-acp@latest` and `codex-acp@latest`, and the CodexBar installer takes the latest release. A new release is therefore picked up without review, runs with the user's login and can change behavior.

`BENCH_ROUTER_ACP_CLAUDE`, `BENCH_ROUTER_ACP_CODEX` and `BENCH_ROUTER_CODEXBAR` replace the command:

- in the environment, or for one host as `KEY=VALUE` lines in `~/.config/bench-router/env`;
- the process environment wins over the file;
- a project's `.env` is never read for them, because the repository under work would then choose a program that runs with the user's login;
- `resume` keeps the command the run started with.

### The refusal reason is in `error.data`

Adapters answer a refused setting with `Internal error` and put the reason in `error.data.details`. The ACP host dropped that field before PR #82 and now appends it to the error message.

### `auto` does not pick ACP on a Herdr host

`--runner auto` resolves to `herdr` when the Shepherdr task and core CLIs are on PATH. Use `bench-router --runner acp` or `BENCH_ROUTER_RUNNER=acp`.

## Procedure

1. Run `bench-router acp-check` after an adapter release, or when an `acp` run fails on a model or effort.
2. Read the refusal reason. An option that the adapter does not offer points to the adapter version; other reasons may not. ^[inferred]
3. To try another version on this host, add the adapter variable with a whole command line to `~/.config/bench-router/env`.
4. Run `acp-check` again.

## Related

- [[projects/bench-router/bench-router]]
- [[projects/bench-router/synthesis/profile-catalog-refresh-gotchas]]
- [[concepts/model-effort-selection]]

## Sources

- [[_raw/_archived/2026-12-30-acp-runner-profile-check]]
