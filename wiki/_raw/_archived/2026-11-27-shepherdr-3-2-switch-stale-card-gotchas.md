---
title: "Shepherdr 3.1→3.2 switch: settling a card whose repo is gone"
category: skills
tags:
  - topic/shepherdr
  - herdr
  - operations
summary: "How to clear a running Shepherdr card whose temp repo was deleted before the 3.2 switch: the shell ignores TERM, done needs the folder, and hc kill finishes it."
tier: supporting
related: []
extends: null
contradicts: null
superseded_by: null
capture_source: claude-session
project: "bench-router"
base_confidence: 0.85
lifecycle: draft
lifecycle_changed: 2026-11-27
provenance:
  extracted: 0.85
  inferred: 0.15
sources:
  - "bench-router session (2026-11-27)"
---

# Shepherdr 3.1→3.2 switch: settling a card whose repo is gone

These gotchas came from switching a second WSL2 host (3.1.14, layout 1, hc 0.1.18) to 3.2.19 with `eval/shepherdr_switch.sh`. A live test (`/tmp/br-real-claude-*/repo`) had left one card in `running`. The test had already deleted its temp repo, so only an idle `bash` stayed open in hc terminal t14. `check` reports this case as "running card with live processes", not as stale, because the shell still runs.

## The leftover shell ignores TERM

**Behavior:** `kill PID` left the idle shell (state `Ss+`, no child processes) running.

**Explanation:** an interactive bash ignores SIGTERM. ^[inferred]

**Workaround / Pattern:** send `kill -HUP PID`. Fall back to `-KILL` if HUP does not end it.

**Confirmed by:** the process was gone after HUP.

## `herdr-task done` needs the folder to exist

**Behavior:** `herdr-task done 1 --folder /tmp/.../repo` fails with "No such folder" once the repo has been deleted. The board file stays at `~/.herdr/tasks/<slug>.json`.

**Workaround / Pattern:**
1. Copy `~/.herdr/tasks` aside.
2. Recreate the folder with `mkdir -p`.
3. Run `herdr-task done 1 --folder …`.
4. Remove the folder again.

**Confirmed by:** "REPO5-1 is done." was printed, and `check` then reported no blockers.

## The installer still flags the terminal after the install

**Behavior:** the `shepherdr update --yes` output reports that task #1 (t14) "still runs in herdr-core's default session, outside Shepherdr". This did not block the install.

**Workaround / Pattern:** run `hc kill t14` from a plain terminal: unset `HC_SESSION`, `HC_TERMINAL_ID` and `HC_SCOPE` so the command targets the `default` session. The installed hc 0.1.18 has no `hc terminal` subcommand.

**Confirmed by:** hc returned `"state":"finished","reason":"killed"`. After that, doctor ended `✓ whole`, and smoke passed all five checks (run `a93ffd21`).

**Notes:** without Docker, the replica rehearsal cannot run, and the switch went ahead without it. Layout 1 → 2 moved the data and left links in `~/.herdr`. The 12 older worktrees stay in `~/.herdr/worktrees`. The record row for this host is in `docs/shepherdr-switch.md`.
