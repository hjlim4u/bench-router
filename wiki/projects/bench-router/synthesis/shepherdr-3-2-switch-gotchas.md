---
title: >-
  Shepherdr 3.1 to 3.2 switch: settling a running card whose repo was deleted
category: projects
tags: [shepherdr, herdr, migration, operations]
summary: >-
  A running card whose temp repo was deleted still blocks the 3.2 switch. Use HUP for the idle shell, a recreated folder for herdr-task done, and hc kill for the terminal.
project: bench-router
tier: supporting
base_confidence: 0.6
provenance:
  extracted: 0.85
  inferred: 0.15
lifecycle: draft
lifecycle_changed: 2026-11-27
valid_from: 2026-11-27
created: 2026-11-27T11:45:18Z
updated: 2026-11-27T11:45:18Z
sources:
  - "bench-router session (2026-11-27)"
relationships:
  - target: "[[projects/bench-router/synthesis/herdr-projects-shepherdr-rename]]"
    type: extends
snapshots:
  - "[[_raw/_archived/2026-11-27-shepherdr-3-2-switch-stale-card-gotchas|2026-11-27-shepherdr-3-2-switch-stale-card-gotchas]]"
---

# Shepherdr 3.1 to 3.2 switch: settling a running card whose repo was deleted

## Context

`eval/shepherdr_switch.sh check` blocks the 3.1 → 3.2.19 switch while any card is `running`. The 3.2 installer counts card state, not processes. One case is missing from the blocker table in `docs/shepherdr-switch.md`: a live test (`/tmp/br-real-claude-*/repo`) deletes its temp repo but leaves its card `running`, with an idle `bash` still open in an hc terminal.

`check` reports this as "running card with live processes", not as stale, because the shell process is alive. Its worktree under `~/.herdr/worktrees/repo/` points at a `.git` directory that no longer exists.

This was seen on a WSL2 host running Shepherdr 3.1.14 at data layout 1, with hc 0.1.18 and no Docker. [[projects/bench-router/synthesis/herdr-projects-shepherdr-rename]] covers the platform rename that 3.x began.

## Finding

Settling the card takes three steps. Each step has its own gotcha.

1. **The idle shell ignores TERM.** `kill PID` leaves the shell (state `Ss+`, no children) running. `kill -HUP PID` ends it. An interactive bash ignores SIGTERM. ^[inferred]
2. **`herdr-task done` needs the folder to exist.**
   - With the repo deleted, `herdr-task done 1 --folder /tmp/.../repo` fails with "No such folder". The board file stays at `~/.herdr/tasks/<slug>.json`.
   - Copy `~/.herdr/tasks` aside, then `mkdir -p` the folder.
   - Run `herdr-task done 1 --folder …`, then remove the folder.
   - The card then reads `done`, and `check` reports no blockers.
3. **The hc terminal outlives the card.**
   - After `shepherdr update --yes`, the installer still reports the task terminal (here `t14`) as running in herdr-core's `default` session, outside Shepherdr. This does not block the install.
   - Run `hc kill t14` from a plain terminal: unset `HC_SESSION`, `HC_TERMINAL_ID` and `HC_SCOPE` so the command targets `default`.
   - hc 0.1.18 has no `hc terminal` subcommand.

After these steps the switch completed:
- `shepherdr doctor` ended with `✓ whole`.
- Layout 1 → 2 moved the data and left links in `~/.herdr`.
- `eval/shepherdr_switch.sh smoke` passed all five checks (run `a93ffd21`).

## Implications

- The replica rehearsal needs Docker. A host without it can still switch on the archive from `backup` plus the rollback runbook. This host did. ^[inferred]
- `/tmp`-based live tests that delete their repo before settling their card leave the same blocker behind. Settle the card before removing the repo, or the next switch needs these manual steps. ^[inferred]
- After the switch, older worktrees stay in `~/.herdr/worktrees` until their tasks finish. New worktrees go to `~/.local/share/shepherdr/worktrees`.

## Related

- [[projects/bench-router/bench-router]]
- [[projects/bench-router/synthesis/herdr-projects-shepherdr-rename]]
- [[projects/bench-router/synthesis/herdr-app-vs-tui-plugin-compat]]

## Sources

- [[_raw/_archived/2026-11-27-shepherdr-3-2-switch-stale-card-gotchas]]
