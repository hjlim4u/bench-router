# ACP capability probe: agy, Claude Code, Codex

Verified 2026-12-14 with `eval/acp_probe.py`: `initialize` (protocol 1, client offers `fs` read/write and `terminal`),
then `session/new` in an empty directory. No prompt was sent, so no model tokens were used.
No agent sent a request back to the client during the probe.

| Agent | ACP entry point | Agent info |
| --- | --- | --- |
| agy 1.5.30 | native `agy acp` (stdio) | `Antigravity ACP Server` 1.5.30 |
| Claude Code 2.1.346 | `npx -y @agentclientprotocol/claude-agent-acp@0.117.1` | `@agentclientprotocol/claude-agent-acp` 0.117.1 |
| codex-cli 0.177.4 | `npx -y @agentclientprotocol/codex-acp@2.14.1` | `@agentclientprotocol/codex-acp` 2.14.1 |

The `@zed-industries/*` adapter packages are deprecated in favour of the `@agentclientprotocol/*` names above.

## Session capabilities (`agentCapabilities.sessionCapabilities`)

| Capability | agy | Claude | Codex |
| --- | --- | --- | --- |
| `loadSession` / `load` | yes | yes | yes |
| `resume` | yes | yes | yes |
| `fork` | yes | yes | yes |
| `list` | yes | yes | yes |
| `close` | yes | yes | yes |
| `delete` | no | yes | yes |
| `options` (`session/options`) | no | yes | yes |
| `title` | no | yes | yes |
| `status` | no | yes | no |
| `additionalDirectories` | yes | yes | yes |
| `systemPrompt` | non-standard `_meta.antigravity.systemPrompt.append` only | `append` and `override` | `append` |

Per the v1.22.0 spec, advertising `systemPrompt` allows `append`; `override` needs `systemPrompt.mode.override`.
In the v1 schema `fork`, `options`, `title`, `status` and `mcpCapabilities.acp` are unstable; the other rows are stable.

## Other capabilities

| Capability | agy | Claude | Codex |
| --- | --- | --- | --- |
| MCP transports (`mcpCapabilities`) | `http` | `http`, `sse`, `acp` | `http`, `acp` (`sse: false`) |
| Steering (`_meta.steering`) | no | yes (+ `promptQueueing`) | yes |
| Session read (`_meta.sessionRead`) | no | yes | yes |
| `quota`, `providers` | no | yes | yes |
| Usage advertised at `initialize` | `_meta.antigravity.turnUsage` | no | no (all three send `usage_update` during turns; see Live turns) |
| Prompt content | image, audio, embedded context | image, embedded context | image, embedded context |
| Auth methods | Google OAuth, Gemini API key, Agent Platform | none listed (uses existing login) | API key, ChatGPT |

## Session configuration (`session/new` result)

| Agent | Config option ids | Modes | Default mode |
| --- | --- | --- | --- |
| agy | `model`, `thought_level` (low–xhigh), `mode` | `default`, `accept-edits`, `auto`, `plan` | `default` |
| Claude | `model`, `effort` (low–max), `fast`, `ultracode`, `mode`, `agent` | `default`, `acceptEdits`, `plan`, `auto`, `bypassPermissions` | `auto` (from user settings) |
| Codex | `model`, `reasoning_effort` (low–ultra), `fast-mode`, `mode`, `collaboration_mode` | `read-only`, `workspace-write`, `agent`, `agent-full-access` | `agent` |

All three use the `thought_level` category for effort, under different ids. agy and Codex also return a legacy
`models` list whose ids embed effort (`gemini-4-neon-high`, `gpt-6.2-sol[high]`); Claude returns aliases
(`opus`, `fable`) plus dated ids, and its `agent` option lists user subagents (`bench-decider`).

## Live turns

Run 2026-12-14 with `eval/acp_turn_probe.py` (plus one shell-command turn per agent) in a throwaway git repo
`a` with a linked worktree `b`. The client advertised no `fs`/`terminal`, and answered every
`session/request_permission` with `allow_once`. Settings applied with `session/set_config_option`, and each was
confirmed in the response: agy `gemini-4-hydrogen`/`thought_level=low`/`default`, Claude `haiku`/`effort=low`/`default`,
Codex `gpt-6-luna`/`reasoning_effort=low`/`read-only`.

| Check | agy | Claude | Codex |
| --- | --- | --- | --- |
| Text from `agent_message_chunk`, then `stopReason=end_turn` | yes | yes | yes |
| Next turn in the same session recalls the first (`ZEBRA-42`) | yes | yes | yes |
| `session/cancel` on the first update → `stopReason=cancelled` | yes (after 17 lines) | yes | yes |
| Same session answers the next prompt after the cancel | yes | yes | yes |
| File write in the chosen mode | written, no permission request | written, no permission request | refused by the read-only sandbox, no request |
| Shell command (`touch`) in the chosen mode | `session/request_permission` (`allow_once`, `reject_once`), ran after allow | ran, no request | refused, no request |
| `session/fork` with `cwd` = worktree `b` | accepted, new id | accepted, new id | accepted, new id |
| Fork recalls the parent's context | yes | yes | yes |
| Fork writes into `b` (not `a`) | yes | yes | yes, although the parent was `read-only` |

Observations:

- Claude's adapter loads the user's Claude Code settings and instructions (it used a lean-ctx MCP tool "per your
  lean-ctx rules"), so its permission prompts follow the user's allow list and never reached the client here.
- Codex's `read-only` refuses inside the agent instead of asking the client. Its fork did not keep `read-only`:
  re-apply the mode after every `session/fork`.
- The cancel callback fired on the first `session/update` of any kind (Codex: `session_info_update` after 0.03 s),
  so the Claude and Codex cancels landed before any text.
- Usage arrives as `usage_update` from all three, not only agy.

## Not verified

Permission requests from Claude and Codex in any mode, `elicitation/*`, cursors and fork at a cursor,
steering mid-turn, `subagents`, and MCP-over-ACP (`mcp/message`) end to end.

## `acp` runner smoke (2026-12-14)

`python3 -m bench_router.cli --runner acp route --profile P --wait-ms 0`, one throwaway repo each, task "create
hello.txt", then `tell` "also create bye.txt", then `collect --wait-ms 400000`.

| Profile | Run | Session config the agent reported | `tell` | Files |
| --- | --- | --- | --- | --- |
| `agy-gemini-4-hydrogen-low` | `completed` / `success` | `model=gemini-4-hydrogen`, `thought_level=low`, `mode=default` | refused: the turn had ended before the message | `hello.txt` |
| `claude-haiku-5-5-low` | `completed` / `success` | `model=haiku`, `effort=low`, `mode=bypassPermissions` | refused: the turn had ended before the message | `hello.txt` |
| `codex-gpt-6-luna-low` | `completed` / `success` | `model=gpt-6-luna`, `reasoning_effort=low`, `mode=agent-full-access` | `queued`, then `delivered` as turn 2 | `hello.txt`, `bye.txt` |

`agy` took `gemini-4-hydrogen-low` as `gemini-4-hydrogen` with `thought_level=low`; Claude's adapter mapped
`claude-haiku-5-5` to its alias `haiku`.

## `answer` smoke (2026-12-15)

An interactive `--runner acp` run of `agy-gemini-4-hydrogen-low` (no `--dangerously-skip-permissions`) in a
throwaway repo, task "run `date > stamp.txt`, then commit stamp.txt". agy asked four times, once per shell command:
`date > stamp.txt && cat stamp.txt`, `git add … && git commit …`, a `git config user.name/email … && git commit`
retry (the repo had no identity), and `sha256sum` of `result.md`. Each time `collect` returned `blocked` with
`diagnostic_tail` "COMMAND: allow (allow_once), deny (reject_once)", `answer --option allow` returned `sent`, and
the next `collect` showed the next request. After the fourth answer the run settled `completed` / `success`.

The first attempt showed the old request once more: `collect` right after `answer` read `acp_pending.json`
before the host (which checks every 0.2 s) had taken the answer. `acp.pending` now ignores a request that
already has its answer on file.

## `cancel` smoke (2026-12-15)

Interrupt and correct: interactive `--runner acp` runs in throwaway repos, task "run `sleep N && date > slow.txt`,
then commit". Once the turn had started, `tell` queued "do not run sleep; create fast.txt containing `corrected`,
commit it, and finish", then `cancel` (`sent`, `turn: 1`, `queued: 1`).

| Profile | Turn 1 state at `cancel` | What the host did | Turn 2 | Run |
| --- | --- | --- | --- | --- |
| `agy-gemini-4-hydrogen-low` | `blocked` on the `sleep 120 …` permission | `session/cancel`, permission answered `cancelled`, turn ended `cancelled` | the queued message; two more permission requests answered `allow` | `completed` / `success`, `fast.txt` committed |
| `codex-gpt-6-luna-low` | `sleep 300 …` running (no permission asked) | `session/cancel`, turn ended `cancelled` | the queued message | `completed` / `success`, `fast.txt` committed |

No `sleep` process was left after either run.

## `resume` smoke (2026-12-15)

The three agents ran in parallel, each in its own throwaway repo. Round 1 was "create a.txt containing alpha and commit it", with agy's permission requests answered `allow`. Once each run had settled, `resume`, then `tell` "What is the name of the file you created earlier in this conversation? Create b.txt whose only content is that file name, commit it, and update the result files", then `collect`.

| Profile | Round 1 | After `resume` + `tell` | `b.txt` |
| --- | --- | --- | --- |
| `agy-gemini-4-hydrogen-low` | `completed` / `success` | `session/resume` of the recorded session; two permission requests answered; `completed` / `success` | `a.txt` |
| `claude-haiku-5-5-low` | `completed` / `success` | `completed` / `success` | `a.txt` |
| `codex-gpt-6-luna-low` | `result_invalid`: its own `printf` quoting broke `result.json` | `result_invalid` for the same reason | `a.txt` |

Each new agent process resumed the session that an earlier, exited process had opened, and answered from round 1's
conversation. After resume each agent listed its config options again, so the host set the model, effort and mode
again (Claude `model=haiku`, `effort=low`; Codex `mode=agent-full-access`). Once all three runs had settled,
`coordination status` reported 0 active slots.
A second `resume` + `tell` round on the same three runs (by accident, through a script import) also worked.

## `fork` smoke (2026-12-15)

`--runner acp route --task T --fork-from CWD RUN` for each of the settled runs above. No profile was given: the
router pinned the source's (`selection.source: fork_pinned`). Prompt: "What is the name of the first file you
created in this conversation? Create c.txt whose only content is that file name, and commit it."

| Profile | Source session -> fork session | Fork worktree | `c.txt` | Run |
| --- | --- | --- | --- | --- |
| `agy-gemini-4-hydrogen-low` | `548ed7a2…` -> `230a0bc2…` | has the source's `a.txt`, `b.txt` | `a.txt` | `completed` / `success` (two permissions answered) |
| `claude-haiku-5-5-low` | `d1ba08c5…` -> `7fe96e28…` | has the source's `a.txt`, `b.txt` | `a.txt` | `completed` / `success` |
| `codex-gpt-6-luna-low` | `01a276e7…` -> `01a276ee…` | has the source's `a.txt`, `b.txt` | `a.txt` | `result_invalid`: its `printf` quoting again broke `result.json` |

Each fork answered from the source conversation, and the source worktree got no `c.txt`. Codex listed its options
after `session/fork`, so the host set `mode=agent-full-access` again, which the fork had dropped in the turn probe.

## Claude adapter 0.120.1 (2026-12-30)

The pin moved from `claude-agent-acp@0.117.1` to `0.120.1` (Claude Code 2.1.358). 0.117.1 returned no effort option
for `claude-opus-5-6` and `claude-sonnet-5-6` (its `opus` and `sonnet` aliases are 5.5), so the host refused those
profiles. The tables above stay as measured with 0.117.1.

- `initialize` and `session/new` (`eval/acp_probe.py`): same `agentCapabilities`, config option ids and modes.
- Model ids: `claude-opus-5-6` -> `opus` (Opus 5.6), `claude-sonnet-5-6` -> `sonnet` (Sonnet 5.6); the 5.5, Haiku 5.5
  and Fable 5.2 ids resolved to their own model. `claude-fable-5-1` was refused on this host by both versions, so the
  bump does not change it.
- `eval/acp_turn_probe.py` (`haiku`, `effort=low`, `default`): recall, `cancel` then next prompt, file write, fork
  recall and fork write into `b` passed; no permission request.
- `--runner acp` smoke, interactive, `claude-sonnet-5-6-low` (`model=sonnet`, `effort=low`, `mode=auto`): `route`,
  `resume` + `tell` and `route --fork-from` all `completed` with the expected files.
- Not repeated: `answer` and `cancel` through the router.

## Default adapters are `@latest` (2026-12-30)

The runner now starts both adapters at `@latest`, so a run may use a release newer than any measured here. The sections
below and above record what each measured version did. Set `BENCH_ROUTER_ACP_CLAUDE` / `BENCH_ROUTER_ACP_CODEX` to a
versioned command to hold one.

## Codex adapter 2.18.0 (2026-12-30)

The pin moved from `codex-acp@2.14.1` to `2.18.0` (codex-cli 0.180.0).

- `initialize` and `session/new`: same config option ids and modes; `sessionCapabilities` gained `_meta.ephemeral`.
- All 52 enabled `codex` profiles accepted their model, effort and mode.
- `eval/acp_turn_probe.py` (`gpt-6-luna`, `reasoning_effort=low`, `read-only`): recall, `cancel` then next prompt and
  fork passed. Changed: the fork of the `read-only` session asked `session/request_permission` before writing, where
  2.14.1 wrote without asking.
- `--runner acp` smoke, interactive, `codex-gpt-6-luna-low`: `route`, `resume` + `tell` and `route --fork-from` all
  `completed` / `success` (`mode=agent-full-access`).
- Not repeated: `answer` and `cancel` through the router.
