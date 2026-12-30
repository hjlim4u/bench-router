# bench-router Detailed Reference

Updated: 2026-10-24. The default selection policy is [Vendor-guided Policy 6](vendor-guided-routing.md), shared across `route`, `parallel`, and installed Skills. Quality and coverage metrics described below serve as diagnostic evidence in `evaluate` formats 1 and 2 and are not used for automated selection. Weighted-sum automated selection and `--policy legacy` have been removed.

This document covers configuration formats, CLI commands, exit codes, evaluation pathways, data refresh mechanisms, live delegation contracts, parallel dispatch, and historical validation records. For a project overview, consult [README](../README.md) first.

---

## Requirements

- Offline evaluation and data refresh run on Linux, WSL2, and Windows. Live Projects execution runs on Linux or WSL2.
- Python 3.11+.
- Evaluation, selection and `route --dry-run` need no Herdr or Agent CLI.
- Live delegation picks a runner with `--runner` (see [Runners](#runners)). `external` needs neither Herdr nor an agent CLI, `local` needs the authenticated Agent CLI, and `herdr` (the `auto` choice when `herdr-task` and `hc` are on PATH) requires Shepherdr 3.x (certified 3.1.14), herdr-core **0.1.17+**, a local space, and authenticated Agent CLIs. The task `cwd` must be the root of a Git repository containing at least one commit. See [docs/projects.md](projects.md).
- Refreshing Artificial Analysis data requires an API key (Free tier suffices).

From a clone, `mise run install` installs the CLI as an editable uv tool (it follows the clone, so `wiki compile` finds `wiki/`) together with the global Agent Skill; rerun it after `git pull` to refresh the Skill copy. Alternatively, install the CLI with `uv tool install /absolute/path/to/bench-router`, then run `bench-router init` to create shared profiles and aliases without overwriting existing files. The installed `bench-router` command works from any directory; `init` is offline and data collection is separate (`bench-router refresh --source mg`). Arena refresh requires the optional extra: `uv tool install '/absolute/path/to/bench-router[arena]'`. Run `uv tool update-shell` and restart the shell if the command is not on PATH.

The core CLI also runs directly as a Python module from the repository root without installation. Set up the development environment using `mise install && mise run setup` or `uv sync --extra arena`. `mise run test` executes the complete offline test suite, and `mise run refresh` performs a `--force` refresh across all sources. Installed packages include the compiled index but not the original wiki; recompilation needs `bench-router wiki compile --vault /absolute/path/to/bench-router/wiki`.

```bash
cd /path/to/bench-router
python3 -m bench_router.cli --help
```

<a id="여러-agent에서-skill-사용-글로벌-또는-프로젝트별-설치"></a>
<a id="using-as-a-skill-across-multiple-agents"></a>
### Using as a Skill Across Multiple Agents (Global or Project-Local Installation)

The `skills/bench-router/` directory contains instructions and agent references only. Install the CLI once per user with `uv tool install /absolute/path/to/bench-router` (or `uv tool install git+https://github.com/hjlim4u/bench-router.git`). This provides `bench-router` and `bench-router-decide` on PATH. Skill installation never bundles the engine, executable scripts, or benchmark index. Global and project-local instruction copies may coexist and use the same runtime.

```bash
# 1. Global installation (-g): connect across all detected agents (Claude Code, Codex, Cursor, Gemini CLI, etc.)
npx skills add hjlim4u/bench-router -g
# (To install from a local clone: npx skills add /abs/path/to/bench-router -g)

# 2. Local installation into a specific project directory
cd /abs/path/to/my-project && npx skills add hjlim4u/bench-router

# 3. Manual symlink installation without Node.js
ln -s "$REPO/skills/bench-router" "$AGENT_SKILLS/bench-router"
```

The Skill invokes the shared `bench-router` and `bench-router-decide` commands. Replace an older installed skill directory completely to remove its bundled `bench_router/` and `scripts/`; update project scripts that import that local engine before removing it. If the old skill engine was committed, remove it from tracking to prevent future worktree copies. Existing worktrees keep their previous checkout. Agents running within the same OS environment share user configuration (`~/.config/bench-router`) and cache (`~/.cache/bench-router`). Because native Windows and WSL implement distinct file-locking primitives, do not share the same physical cache between Windows and WSL concurrently. Running within a single unified environment allows safe sharing without duplication. `route` never modifies the cache; schedule periodic `refresh` runs in only one place per user. Manual `refresh` shares the same locks and cache. On Windows, register the `refresh` command once in Windows Task Scheduler.

---

## Inspecting retained worktrees

`route` and `parallel` sweep the repository before each live dispatch, and `bench-router prune --cwd REPO [--dry-run]` runs the same sweep on demand. It removes a worktree and its branch only when all of these hold:
- No run in the repository is unsettled.
- The branch was made by the router (`br/...`, or board `work/N-br-...`).
- The checkout is older than an hour and clean (`git status --porcelain`).
- It holds no run receipts (old-layout parallel members keep theirs inside).
- It contains no kept worktree.
- The branch has no commits outside `HEAD`, or merging it into `HEAD` would leave `HEAD`'s tree unchanged (work merged by squash or rebase; `git merge-tree --write-tree`, Git 2.38+), or every commit of the branch already has a patch-equivalent commit in `HEAD` (`git cherry`; rebased work that `HEAD` changed further).

Everything else is reported under `kept` with a reason. Ignored files go with a removed checkout. A `completed` run's result is copied next to its receipt first, but the rejected result files of a `result_invalid` or `execution_failed` run are not. Uncommitted changes are never compared with `HEAD`: such a checkout stays `uncommitted changes` until it is reviewed by hand, as described below.

The router preserves worktrees, branches, receipts, and results for review and recovery; completion does not mean the changes were accepted. Start with `git -C REPO worktree list --porcelain` and the run or group records under `REPO/.bench-router/`. Match each worktree to its runner and receipt, and use `collect` or the Herdr board to establish that the worker has stopped. A missing or uncertain receipt is not proof it is safe to remove.

For each candidate, inspect `git -C WORKTREE status --short --untracked-files=all`, `git -C WORKTREE status --short --ignored` (ignored files may include results), and its branch commits and unmerged changes. Save or adopt needed changes and results, and check whether `resume` or old-group recovery still needs the checkout. Inspect nested worktrees independently. Only after these checks, explicitly run `git -C REPO worktree remove WORKTREE`; do not use `--force` to discard changes. Branches and receipts are separate and are not removed by this command. Herdr-owned worktrees also require checking the board's lifecycle before removal. Never recursively delete `.bench-router` to clean worktrees.

### Run and admission record retention (opt-in)

Nothing is deleted from run or admission records unless you ask. Two commands trim old records:

- `bench-router prune --cwd REPO --runs-older-than DAYS [--dry-run]` does only run retention (no worktree sweep). It holds the repository's dispatch lock and looks at every receipt under `REPO/.bench-router/runs/`, group members (`groups/*/members/*/.bench-router/runs/`) and old-layout member worktrees. A run qualifies when its status is settled (`completed`, `result_invalid`, `execution_failed`), its receipt's `updated_at` is older than DAYS, and no active admission record references it (by `run_id` or by the same cwd/task_id/round key). Its `decision.json` is rewritten without the evaluate `assessment`, which is most of the file. The rest of `decision.json` stays because the same-(task_id, round) re-run check reads it (`warnings`, `selection`) and returns it; `output()` already leaves `assessment` out, so a re-run's answer is unchanged. `receipt.json` (read by `receipts()`, `collect`, `feedback`, the re-run check and the worktree sweep), `result.md`/`result.json`, `feedback.jsonl`, `messages.jsonl`, `input.txt`, `output.log` and `exit_code` are kept for collect and audit history. The output lists each run with what was removed and the bytes freed, plus a total; `--dry-run` writes nothing.
- `bench-router coordination prune --older-than DAYS [--dry-run]` deletes, under the global admission lock, inactive admission records (`KEY.json`) whose `updated_at` is older than DAYS and lists their keys under `removed`. Active records are never deleted. `.lock` files are never deleted: a holder and a later caller would otherwise lock different inodes. A pruned key no longer blocks a different backend, input or binding for that task_id/round; the run's receipt in its cwd still makes a same-round re-run collect instead of re-sending.

DAYS must be a positive integer (validation error, exit 2, otherwise).

---

## Configuration

The default configuration directory is `$XDG_CONFIG_HOME/bench-router` (`~/.config/bench-router`), configurable via `--config-dir`. The default cache directory is `$XDG_CACHE_HOME/bench-router` (`~/.cache/bench-router`), configurable via `--cache-dir`.

| File / Environment Variable | Required | Description |
|---|---|---|
| `profiles.toml` | **Yes** | Inventory of candidate Agent profiles |
| `aliases.toml` | No (Recommended) | Source model string → profile `model_id` mapping (refer to `unmatched_sample` in `status`) |
| `categories.toml` | No | Uses internal `bench_router/categories.toml` if absent |
| `env` | No | API key storage (recommended permissions: `chmod 600`). Load via `set -a; . ~/.config/bench-router/env; set +a` |
| `ARTIFICIAL_ANALYSIS_API_KEY` | No (for `aa` refresh) | Free API key for Artificial Analysis. Public `arena`, `mg` and `tb_auto` data and `wiki compile` work without it |
| `TYPESAFE_API_KEY` (or `JEV_API_KEY`) | No (for Skill decisions) | Optional external API key for Jev in `evaluate --format 3` (unless `--offline`), live route/parallel, or `decide.py`. If absent or failed, falls back to native decision packets handled by the host agent's `bench-decider` |

<a id="profilestoml"></a>
### profiles.toml

Routing operates at the **profile** granularity (Agent CLI + model + execution configuration). In schema 1.0 all keys are required; unrecognized keys trigger configuration errors. Schema 2.0 adds caller-owned profiles (below).

```toml
schema_version = "1.0"

[[profile]]
id = "claude-opus-medium"                            # [a-z][a-z0-9_-]{0,47}
enabled = true
kind = "claude"                                      # herdr --kind value; must match executable
executable = "claude"
args = ["--model", "claude-opus-5-5", "--effort", "medium"]  # model and effort settings only
model_id = "claude-opus-5-5"                         # canonical ID benchmark names resolve to
harness_id = "claude-code"                           # for exact benchmark matching
reasoning_effort = "medium"                          # "unknown" prevents exact matching
config_revision = "2026-10-12c"                      # change config → update revision → shifts fingerprint
cost_tier = "high"                                   # low | medium | high (policy relative tier, not billing cost)
inference_local = false
context_tokens = 0                                   # 0 = unknown → fails min_context_tokens constraints
capabilities = ["filesystem_write"]

[[profile]]
id = "codex-sol-medium"
enabled = true
kind = "codex"
executable = "codex"
args = ["-m", "gpt-6.2-sol", "-c", "model_reasoning_effort=\"medium\""]
model_id = "gpt-6.2-sol"
harness_id = "codex-cli"
reasoning_effort = "medium"
config_revision = "2026-10-12"
cost_tier = "medium"
inference_local = false
context_tokens = 0
capabilities = ["filesystem_write"]
```

The model names and effort levels above are illustrative. Confirm supported models using the target CLI or `bench-router profiles discover`. `args` can only translate `--model`/`-m`, `--effort`, and Codex `-c model_reasoning_effort="E"` into herdr-task settings. Passing other flags (such as `--permission-mode`, `-s`, `-a`) terminates with `execution_failed` prior to submission.

Interactive permissions follow the user’s CLI settings and Shepherdr settings. The old `worker.access` option does not exist in Shepherdr. Questions and permissions pause in `blocked`. For details, see [Projects Profiles and Permissions](projects.md#profiles-and-permissions).

Live `route`, `parallel`, and opt-in `evaluate --preflight` check executable availability, native `agy models`, then CodexBar usage. Static task constraints run before network probes. Every applicable shared or model-specific quota window must retain at least the default 5% reserve (`BENCH_ROUTER_MIN_REMAINING` overrides it); missing or stale quota excludes the profile. Live outputs expose sanitized `preflight` observations and advisory pace outside selection digests. Claude Pro Fable additionally requires fresh same-account Claude.ai Usage credits and available reported spend limits. CodexBar is found on PATH or through `BENCH_ROUTER_CODEXBAR`. Install, authentication, freshness rules, reason codes, and native reporting commands are documented in [CodexBar](codexbar.md). Offline and external runs skip these probes.

The Skill uses `evaluate --preflight --format 3` before requesting paid decisions and retains `--preflight` on response replays. Known unavailable profiles are excluded from guidance and benchmark comparisons; when none remain, no decision request is made. Format 3 records the assessed `inputs.eligible_profiles` cohort so offline selection validation does not reintroduce excluded profiles. Live dispatch rechecks availability and may reject a stale assessment. Use the same global `--runner` for assessment and dispatch; `external` skips local probes. Plain `evaluate` and `route --dry-run` remain offline. If availability changes invalidate a response digest, restart assessment with fresh packets.

#### Caller-owned profiles (schema 2.0)

`schema_version = "2.0"` accepts the same keys, but `kind`, `executable` and `args` go all together or not at all. A profile with all three is a CLI profile, validated and fingerprinted exactly as in 1.0. A profile without them is caller-owned: the caller's executor (API, host Agent tool, external CLI) runs it by profile ID. Its fingerprint hashes only `model_id`, `harness_id`, `reasoning_effort` and `config_revision` (fingerprint version 2), so bump `config_revision` whenever the caller's execution setup changes. Do not put URLs, API keys or commands in profiles. The `herdr` and `local` runners exclude caller-owned profiles with `unsupported_execution_profile` and never convert them to a CLI; the `external` runner hands them to the caller. 1.0 files keep working unchanged.

```toml
schema_version = "2.0"

[[profile]]
id = "caller-agent-example"
enabled = false
model_id = "REPLACE_WITH_CANONICAL_MODEL_ID"
harness_id = "caller-tool-harness"
reasoning_effort = "unknown"
config_revision = "replace-after-verification"
cost_tier = "high"
inference_local = false
context_tokens = 0
capabilities = []
```

`profiles discover [--force]` generates candidate configurations in `profiles.toml` from installed CLIs. Codex inspects `models_cache.json` and per-model effort; Claude inspects guidelines models and CLI help effort flags; agy inspects account model listings. Usage history is not used as a runnable model catalog. Generated profiles default to `enabled=true`; `context_tokens` comes from the Codex cache's `context_window` and is `0` (unknown) for Claude and agy; `cost_tier` follows the cached AA list output price per 1M tokens (< $5 low, < $20 medium, otherwise high; `high` when unpriced or before an AA refresh). Review permissions, capabilities, context limits, and live account invocation status before use. Overwriting existing files requires `--force`; `--merge` instead appends only profiles whose ID or (kind, model, effort) is not already present and lists existing CLI profiles whose model discovery no longer finds under `not_discovered` for review. In existing entries `--merge` changes only the `context_tokens` of Codex models, to the Codex cache's value, overwriting a hand-set one; each change is reported under `context_tokens` with its `from` and `to`. A new Claude or agy effort takes the lowest nonzero `context_tokens` configured for the same model and CLI; a new model stays `0` until you set it.

<a id="aliasestoml"></a>
### aliases.toml

Because external sources name models differently, specify **verbatim source string → canonical ID** mappings here. This table serves as an explicit override mechanism.

Even without aliases, `refresh` normalizes source names to profile `model_id`: ignoring case, dots, spaces, and hyphens, and stripping trailing effort annotations (`(High)`, `-high`). For example, `Claude Opus 5.5 (High)`, `claude-opus-5.5-high`, and `claude-opus-5-5` all resolve to `claude-opus-5-5`. Adding a new profile automatically links matching names on the next refresh. Explicit aliases take precedence over automated normalization.

What automated normalization does not match: divergent suffixes such as `-preview`, `(xHigh, Codex Harness)`, or unconfigured models. Map them manually as follows. Rows with explicit effort match profile effort first, falling back to rows without effort:

```toml
[tb_auto]
"Gemini 3.1 Pro" = "gemini-3.1-pro-preview"

[arena]
"GPT-6 Luna (xHigh, Codex Harness)" = "gpt-6-luna"
```

Do not add aliases for names normalization already links; they only hide real gaps from `unmatched`.

Unmatched names can be inspected via `unmatched_count` and `unmatched_sample` in `status`.

---

## Commands

All commands emit a **single JSON object** to stdout (except `explain` and `evidence --format table`, which output text). Diagnostic logs go to stderr. Global options include `--config-dir`, `--cache-dir`, and `--herdr-space SPACE` (`BENCH_ROUTER_SPACE`, or per-repo `.bench-router/shepherdr.json`). `--herdr-session` is a legacy alias for space selection. Executable paths default to `herdr-task` and `hc`, overridden by `BENCH_ROUTER_TASKS` and `BENCH_ROUTER_HC`. Recovery uses the recorded space.

| Command | Action |
|---|---|
| `refresh [--source aa\|arena\|mg\|tb_auto\|or] [--force] [--vault DIR]` | Fetches automated sources and compiles reviewed wiki pages (`index.json`) → publishes snapshot. Skips if within TTL. First disables profiles whose models `guidelines.toml` lists as `retired` by an official vendor notice (backup `profiles.toml.bak-YYYY-MM-DD`, reported under `retired`) |
| `refresh --source swe\|tb --import FILE` | Imports approved manual benchmark results |
| `prune --cwd REPO [--dry-run]` | Removes router worktrees whose work is already in `HEAD` and lists the rest with reasons; also runs before each live `route`/`parallel` |
| `prune --cwd REPO --runs-older-than DAYS [--dry-run]` | Opt-in run retention only: drops the evaluate assessment from `decision.json` of settled runs older than DAYS that no active admission references ([retention](#run-and-admission-record-retention-opt-in)) |
| `wiki compile [--vault DIR] [--check]` | Compiles reviewed benchmark wiki pages into `index.json` (`--check` validates only) |
| `wiki facets` | Emits vocabulary, descriptions, and rule mappings available for tagging in `task.facets` |
| `evidence --task FILE [--format json\|table] [--max-units N]` | Emits per-profile benchmark evidence matching task facets (no sums or rankings; read-only) |
| `acp-check` | Starts each ACP agent and sets every enabled profile's model, effort and mode as a headless run would, with no prompt; lists refused profiles with the adapter's reason; exit 16 when any is refused |
| `status` | Reports source ages, failure counts, last errors, unmatched models, and snapshot/config consistency |
| `profiles discover [--force]` | Discovers installed CLIs and generates candidate profiles (requires `--force` to overwrite) |
| `route --task FILE --dry-run` | Generates offline decision packets; validates saved responses or selection records (no network, herdr, or disk writes) |
| `explain --task FILE [--context FILE]` | Outputs human-readable candidate rationale, evidence, disqualifications, constraint results, and metrics |
| `evaluate --task FILE [--context FILE] [--format 1\|2\|3] [--preflight]` | Evaluates facts (schema 2.0 default) / format 3 evaluates phased suitability and evidence (schema 4.0; no selection); opt-in preflight filters unavailable profiles before decision requests |
| `select --assessment FILE --profile ID --policy-id ID --policy-version V --reason TEXT [--accept-provisional]` | Produces selection 6.0 from a completed format 3 assessment; save only the inner `selection` object |
| `evaluate --format 3 --task FILE --state-dir DIR [--answer N=FILE ... --decider-model MODEL]` | Opt-in working folder: stores the full assessment in `DIR/assessment.json`, writes pending requests to `DIR/request-N.json`, builds the next decision response from the stored completed stages plus each decider reply, and prints a compact view. One folder per task and round; a folder with an assessment accepts only answers to its pending requests; failed replays leave it unchanged |
| `select --state-dir DIR --profile ID ...` / `route --task FILE --state-dir DIR [--dry-run]` | Select from `DIR/assessment.json` into `DIR/select.json`; route uses that selection only while it matches the current assessment and prints a compact view (writes nothing to the folder) |
| `route --task FILE --selection FILE` | Dispatches the profile chosen by the Orchestrator with selection evidence; returns `stale_assessment` if inputs changed |
| `route --task FILE [--wait-ms N]` | Selects profile, delegates via Herdr, and waits/collects within timeout budget; `--wait-ms 0` returns immediately after dispatch |
| `route --task FILE --selection FILE --wait-ms 0 --notify-codex` | Single local headless run only; an observer queues a completion message to the calling Codex CLI thread (`CODEX_THREAD_ID`) when the run settles |
| `parallel --group FILE [--dry-run]` | Dispatches multiple agents into isolated worktrees in parallel ([Parallel Dispatch](#parallel-dispatch-and-collaboration-levels)) |
| `collect --run-id ID --cwd DIR [--wait-ms N]` | Observes and collects an active run; **never re-sends prompts** |
| `collect --run CWD ID [--run …] --until any\|all [--wait-ms N]` | Observes multiple runs until one (`any`) or all (`all`) settle |
| `stop --cwd DIR [--run-id ID]` | Stops an active run (board `stop`, or closes workspace for headless tasks); next collect records `execution_failed` |
| `resume --run-id ID --cwd DIR` | Reopens a closed board task and agent conversation in the same session (no prompt sent) |
| `tell --cwd DIR [--run-id ID] --message TEXT \| --message-file F` | Delivers a message to an active or resumed agent; logged in `runs/ID/messages.jsonl`; never sent autonomously |
| `feedback --run-id ID --cwd DIR --outcome success\|partial\|fail [--evaluator X] [--note Y]` | Records Orchestrator verification verdict |
| `coordination status\|release\|feedback` | Inspects shared active executions (limit 4), releases slots after confirming worker stoppage (`release`), and records adoption |
| `coordination prune --older-than DAYS [--dry-run]` | Deletes inactive admission records unchanged for DAYS; keeps active records and every `.lock` file ([retention](#run-and-admission-record-retention-opt-in)) |

### Example Usage

```bash
export PATH="$HOME/.local/bin:$PATH"                 # herdr, claude, codex
set -a; . ~/.config/bench-router/env; set +a          # AA API key

bench-router refresh                       # aa, arena, mg, tb_auto + wiki index
bench-router status
bench-router route --task task.json --dry-run
bench-router explain --task task.json
bench-router evidence --task task.json --format table
bench-router --herdr-space SPACE route --task task.json      # live delegation
bench-router collect --run-id <RUN_ID> --cwd /abs/project --wait-ms 60000
bench-router feedback --run-id <RUN_ID> --cwd /abs/project --outcome success --evaluator orchestrator
```

### Exit Codes

| Code | Meaning |
|---|---|
| 0 | `selected` (dry-run), `completed`, normal termination for refresh/status/feedback |
| 2 | Invalid input, configuration, or argument error |
| 10 | `blocked` — Agent is paused waiting on user approval or prompt response |
| 11 | `timed_out` / `delivery_uncertain` — Execution may still be active; check via `collect`. `handed_off` — external runner: run the returned `invocation`, then `collect` |
| 12 | `execution_failed` / `result_invalid` |
| 13 | `no_eligible_profile` — Task not dispatched |
| 14 | `conflict` — Incompatible task/round content, unresolved runs, or lock contention; `stale_assessment` — Task, config, snapshot, or context changed after evaluation |
| 15 | Internal storage or I/O error |
| 16 | Partial or complete failure during refresh (last-good data preserved) |
| 17 | `decision_required` — Pending native decision packet resolution / `decision_unavailable` — Decision impossible or abstained; not dispatched |

---

## Input: task.json

```json
{
  "schema_version": "1.0",
  "task_id": "fix-pager-001",
  "round": 1,
  "summary": "Fix an off-by-one bug in pager.paginate.",
  "prompt": "paginate(...) in pager.py skips the first page. Please resolve.",
  "cwd": "/home/me/project",
  "context_files": ["pager.py"],
  "constraints": {"max_cost_tier": "high", "min_context_tokens": 0, "local_only": false,
                  "timeout_ms": 900000, "required_capabilities": ["filesystem_write"]},
  "priority": "balanced",
  "exclude_profiles": [],
  "profile_filter": {"include": {"vendor": ["openai"]}, "exclude": {"effort": ["xhigh"]}}
}
```

- Required: `schema_version`, `task_id` (`[A-Za-z0-9][A-Za-z0-9_-]{0,63}`), `round` (≥1), `summary` (≤4000 chars), `prompt` (≤256 KiB), `cwd` (existing absolute path).
- Optional: `profile_filter` (`{"include"|"exclude": {"vendor"|"model"|"effort": [..]}}`, exact IDs; vendors come from the guide's model list, so unguided models fail vendor rules). It is an eligibility constraint, so guidance requests shrink to the remaining vendors. One included model and effort that leave a single eligible profile skip all decision stages (`user_specified`); an included model alone restricts guidance to its rows and skips the benchmark review when one suitable profile remains.
- Optional: `facets` (`{axis: [value]}`). Used when the Orchestrator explicitly tags task characteristics defined in `wiki facets`, reflected in `evidence` table queries.
- Unrecognized keys, NaN/Infinity, duplicate JSON keys, invalid UTF-8, and `context_files` pointing outside `cwd` return exit code 2.
- During live dispatch, the prompt combined with execution contract text must not exceed 120 KiB, because Herdr passes prompts strictly as single argv arguments.
- **`cwd` must be trusted by target Agent CLIs in advance.** Unrecognized directories trigger trust confirmation dialogs in Claude Code or Codex, resulting in `blocked`. The router never automates security confirmations.

---

## Selection Methodology

Default `route` evaluates task analysis, vendor guidance, and benchmark relevance under Policy 6. Multiple viable candidates request upstream selection. `evaluate --format 3` (schema 4.0) → `select` → `route --selection` produces selection schema 6.0; automated single-candidate selection produces schema 5.0. Historical vendor-guided schemas 3.0 and 4.0 require re-evaluation. Detailed decision flows, responses, and digests follow [Vendor-guided Routing Policy](vendor-guided-routing.md); legacy 2.0 overrides follow [Routing Contracts](routing-contracts.md).

The classification and quality/coverage formulas below apply to default fact evaluations in `evaluate --format 1|2`. They are distinct from semantic suitability under vendor guidance and do not rank candidates.

1. **Classification**
   - Applies summary keyword and `context_files` extension rules. A category is adopted only when two or more distinct rules match within that single category.
   - Unmatched tasks fall back to `general`, recording `fallback_reason`.
2. **Hard Constraints**: Applies `enabled`, `exclude_profiles`, `profile_filter`, `max_cost_tier`, `min_context_tokens`, `required_capabilities`, and `local_only`. If context is provided, `tokens.required_context` and `max_estimated_cost_usd` are applied (`routing.CONSTRAINTS`). Live mode checks executable/kind consistency, PATH availability, `agy models`, and CodexBar model quotas and required credits. Unsupported arguments are rejected prior to submission.
3. **Evidence and Scoring**
   - Category weights `w` and evidence mappings `v` compute evidence weights `a_b = Σ w_c·v_cb`.
   - Normalizes percentiles across the cohort population (`(mean rank − 1)/(N − 1)`, or 0.5 if N=1).
   - Coverage `C` represents the sum of observed evidence weights.
   - Quality `Q = C·Q_obs + (1−C)·0.5 − 0.1·(1−C)`. Missing data receives a prior of 0.5 and a penalty of 0.1; an empirical score of 0 is not treated as missing.
4. **Selection**: `Q` and `C` are informational evidence; candidates are ordered by profile ID. Using `select` requires completing format 3 decisions. Manual selections based on format 1 or 2 constitute schema 2.0 overrides. If no executable candidate exists, returns `no_eligible_profile` (exit 13).

Default category evidence mappings (`categories.toml`):

| Category | Evidence (Weights) |
|---|---|
| coding_repo | swe_verified_exact 0.6, aa_intelligence 0.4 |
| terminal_ops | terminal_exact 0.7, aa_intelligence 0.3 |
| code_gen | aa_intelligence 1.0 |
| webdev | arena_webdev 0.6, aa_intelligence 0.4 |
| math_reasoning | arena_text_math 1.0 |
| analysis | aa_intelligence 0.6, arena_text 0.4 |
| writing | arena_text 1.0 |
| vision_doc | arena_document 0.5, arena_vision 0.5 |
| general | aa_intelligence 1.0 |

Default evaluations provide `quality`, `coverage`, `coverage_band`, `exact_evidence_weight`, raw values, normalized values, scopes, cohorts, conditions, revisions, timestamps, and `missing_reason` per candidate. Format 2 nests these under `candidates[].evaluations.benchmark`; format 1 flattens them into `candidates[]`. Composite scores, legacy scores, and cost proxies are omitted. Real semantic decision evidence resides in `decision.evaluation` or `selection.decision.evaluation`; full candidate suitability is inspected in format 3. The initial 3 candidates summarized in CLI route output follow profile ID order, not a quality ranking.

---

## Data Collection (refresh)

| Source | Method | Evidence | TTL / Max Allowed Age |
|---|---|---|---|
| `aa` | Artificial Analysis Free API, full pagination | `aa_intelligence`, `aa_coding`, and active wiki units (`aa:*`) | 24h / 7d |
| `arena` | LMArena `leaderboard-dataset` (CC BY 4.0), config-specific `latest` Parquet pinned to revision SHA (decoded via `pyarrow`, category filtered locally) | `arena_text`, `arena_text_math`, `arena_webdev`, `arena_document`, `arena_vision`, and active wiki units (`arena:*`) | 24h / 7d |
| `mg` | The Model Gap (`themodelgap.com/data`, CC BY 4.0) JSON | Active wiki units (`mg:*`) | 24h / 7d |
| `swe` | Manual `--import` results, pinned to SWE-bench Verified | `swe_verified_exact` | 168h / 30d |
| `tb` | Manual `--import` results, pinned to Terminal-Bench 4.0 | `terminal_exact` | 168h / 30d |
| `tb_auto` | Official Terminal-Bench 4.0 page hydration, published model/effort/agent retained as model proxies | `terminal_proxy` | 168h / 30d |
| `or` | OpenRouter keyless daily `benchmark-leaderboard` export (CC BY 4.0): `latest.manifest.json` → dated JSON, SHA-256 checked on raw bytes; an export older than 7 days fails. Per model: newest version, then the `auto-routing` row, else the median provider | Active wiki units (`or:*`) | 24h / 7d |

- **Response Handling**: 20 MiB response cap; request limits: aa 50, arena 300, mg 4, tb_auto 3. Status 401, 403, and 429 are never retried; 5xx and network errors retry up to 2 times.
- **Timeouts**: Global timeout of **180s** per source (**600s** for arena). Per-request timeouts and backoffs dynamically scale down within remaining budgets.
- **Failure Recovery**: If any page fails or schemas diverge, new data for that source is not published, retaining last-good snapshots. Identical payloads mark `unchanged` and update check timestamps.
- **Storage**: SQLite (`bench-router.db`: sources / snapshots / observations) retains the 3 most recent raw payloads per source. Concurrent refreshes are blocked via OS file locks.
- **Publishing**: `snapshot.json` is written to a temporary file, fsynced, and swapped via `os.replace`. The prior valid snapshot moves to `snapshot.last-good.json`; reproducible copies remain in `snapshots/` for 30 days.
- **Router Consumption**: If the snapshot is missing or corrupted, last-good is used. If unavailable, default policies flag missing evaluations and request provisional decisions. `route` never triggers refresh runs.
- **Arena Name Collisions**: Multiple entries with identical names can occur in source data. They are included in cohorts but disambiguated as `name#rank=N` to prevent accidental name-only matches.

Manual import format (`--import FILE`):

```json
{"schema_version": "1.0", "evidence_id": "terminal_exact",
 "source_url": "https://www.tbench.ai/", "attribution": "Terminal-Bench",
 "published_at": "2026-10-01",
 "benchmark": {"suite": "terminal-bench", "version": "4.0", "subset": "core",
               "metric": "resolved_rate", "direction": "higher", "variant": "default",
               "dataset_revision": "v4.0.0", "evaluation_harness": "terminal-bench-official",
               "aggregation": "pass@1_mean_5"},
 "rows": [{"model_id": "claude-opus-5-5", "harness_id": "claude-code",
           "reasoning_effort": "high", "raw": 0.61}]}
```

`harness_id` identifies the agent scaffold (e.g. Claude Code); `evaluation_harness` identifies the evaluation and scoring harness. `model_id` records the exact evaluated model version. Scores are grouped into normalized cohorts only when benchmark versions, dataset revisions, variants, evaluation harnesses, scaffolds, reasoning efforts, and aggregation methods match. Exact evidence requires matching profile `model_id`, `harness_id`, and `reasoning_effort`. Existing exact scores in cache lacking new conditions are excluded as `missing_conditions` until re-imported. Automated metrics lacking explicit conditions record `null` and serve strictly as model-level proxy evidence.

<a id="정기-실행-예시-설치하지-않음"></a>
<a id="periodic-execution-example-not-installed"></a>
### Periodic Execution (Example, Not Installed)

`refresh` executes once and exits. It skips a source only while its age is at most `ttl_hours - 1` (one hour of slack, so a daily timer still refreshes 24h sources if it starts slightly earlier than the day before), and leaves `snapshot.json` untouched when the rebuilt snapshot content has not changed. The following systemd example applies to Linux or WSL2; users must configure and activate services and timers independently. On Windows, use Windows Task Scheduler.

```ini
# ~/.config/systemd/user/bench-router-refresh.service
[Service]
Type=oneshot
WorkingDirectory=/path/to/bench-router-handoff
EnvironmentFile=%h/.config/bench-router/env
ExecStart=/usr/bin/python3 -m bench_router.cli refresh

# ~/.config/systemd/user/bench-router-refresh.timer
[Timer]
OnCalendar=*-*-* 06:00:00
Persistent=true
[Install]
WantedBy=timers.target
```

---

## Live Dispatch and Result Contracts

<a id="runners"></a>
### Runners

The global `--runner auto|herdr|herdr-tui|local|acp|external` option (env `BENCH_ROUTER_RUNNER`, default `auto`) selects the executor of a new live `route`/`parallel` run. `auto` resolves to `herdr` when both `herdr-task` and `hc` are on PATH; otherwise to `local` for a headless task and to `acp` for an interactive one (a parallel group with any interactive task uses `acp`). `herdr-tui` is never chosen automatically. The choice is recorded as the receipt `backend` (`shepherdr-3`, `herdr-tui-1`, `local-1`, `acp-1`, `external-1`). `collect`, `stop` and re-dispatch of the same task/round follow the recorded backend, not the current flag. Every runner shares the receipt, coordination (four-active limit, overlap guard), nonce and result contract below.

| Runner | Executes | Tasks | Worktree | `stop` | `tell`/`resume` |
|---|---|---|---|---|---|
| `herdr` | Shepherdr task agent or core terminal (headless output also teed to `runs/RUN/output.log`) | interactive, headless | herdr-task/hc | hc kill | yes (interactive runs) |
| `local` | profile one-shot CLI as a detached `sh -c` subprocess (own session, output in `runs/RUN/output.log`) | headless only | `git worktree add` under `.bench-router/worktrees/runs/RUN` | SIGTERM to the process group | no |
| `herdr-tui` | interactive: `herdr agent start` in the root pane of its own herdr TUI workspace, then one `herdr agent prompt --wait --until working`; headless: the same `sh -c` one-shot CLI typed into that pane (`pane run`; output teed to `runs/RUN/output.log`). The workspace is closed once a run completes; `collect`/`stop`/`tell` from another herdr server (`herdr status server` socket) are refused as `delivery_uncertain` | interactive, headless | same as local | `herdr workspace close` (ends the agent or CLI) | `tell` yes (interactive: `herdr agent prompt`), `resume` no |
| `acp` | a detached host process (`python -m bench_router.acp`, own session, output in `runs/RUN/output.log`, agent stderr in `runs/RUN/agent.stderr.log`) that starts the profile's Agent Client Protocol agent (`agy acp`, or the latest `claude-agent-acp` / `codex-acp` adapters through `npx`; `BENCH_ROUTER_ACP_CLAUDE` / `BENCH_ROUTER_ACP_CODEX` replace an adapter's whole command line, e.g. `npx -y @agentclientprotocol/codex-acp@latest` or an installed `codex-acp`. Name a program on PATH or an absolute path: the host runs it in the run's worktree. `resume` keeps the command the run started with. To keep a choice for one host, put the variable as a `KEY=VALUE` line (no surrounding quotes needed) in the config folder's `env` file; the process environment wins, and a project's `.env` is never read for it. `acp-check` tries the current commands against every enabled profile. A new adapter release is picked up without review and runs with your login and, headless, without permission prompts; set a variable to a version to hold it), opens one session in the worktree, sets the profile's model and effort as session config options, sends the prompt, then each queued `tell` as a further turn, and exits with `exit_code` 0 when the last turn ended `end_turn`, 2 when it ended any other way (the run settles as failed, whatever result files exist) and 1 when the host failed before a turn started (result files of an earlier turn still count). Headless runs never ask: agy gets `--dangerously-skip-permissions`, Claude and Codex the never-ask mode, and any permission request is answered `allow_once`. Interactive runs keep the user's permission settings (Codex still `agent-full-access`, as its sandbox cannot commit in a git worktree): a permission request is written to `runs/RUN/acp_pending.json`, the run collects as `blocked` with the request and its option ids in `diagnostic_tail`, and `answer --option ID` replies. A refused model or effort fails the run before any prompt | interactive, headless | same as local | SIGTERM to the process group (host and agent) | `answer`, `cancel` and `tell` (interactive runs). `tell` is queued and sent as the next turn after the current one; it is refused once the host took its last turn. `cancel` sends `session/cancel` for the running turn (named in `runs/RUN/acp_turn`), answers a waiting permission request `cancelled`, and the host goes on with the next queued message; with none queued the run ends and settles as failed. Queue the correction with `tell` first. `resume` on a settled interactive run reopens it: it takes an admission slot again (refused at the limit or on overlap) with a fresh deadline, a new host resumes the recorded session (`session/resume`) and waits 300 s for the first `tell`, and `collect` waits for those turns and validates the result files again; with no `tell` the session closes and the run settles as before. `route --fork-from CWD RUN_ID` (or a group task's `fork_from: {cwd, run_id}`) starts a new run from a settled interactive acp run: the worktree branches from its branch, the host forks its session (`session/fork`) into the new worktree, the profile is the source's (a different selection is refused), and the task prompt is the first turn |
| `external` | nothing; the caller runs the agent | any | same as local | records the caller's statement that its agent stopped | no |

`external` returns `handed_off` (exit 11) plus `invocation`: `cwd` (worktree), `prompt_path` (prompt with result contract), `result_dir`, `argv` (suggested one-shot CLI for CLI profiles, else null), `model_id` and `deadline_at`. It does not probe local CLIs (availability stays unverified), so schema 2.0 caller-owned profiles are eligible; `local` and `herdr` exclude them as `unsupported_execution_profile`. `collect` on an external run completes once `result_dir` holds a valid `result.json`/`result.md` pair; a re-dispatch of the same round reports without waiting.

`acp` excludes profiles whose kind has no ACP agent (`acp_agent_unsupported`) or whose launcher (`agy`, `npx`) is not on PATH (`acp_launcher_not_found`). Its runs collect, stop and recover exactly like `local` runs.

`local` reports `delivery_uncertain` when the PID was not recorded or the process group is gone without an exit code, a stop or a signal; collect again. `stop` on a vanished group returns `delivery_uncertain` with error `stop_uncertain`, and `coordination release` on an uncertain run of any runner settles its receipt (from `exit_code` when there is one, else as failed); when the receipt or its folder is gone it only frees the slot.

Live `route` (without `--dry-run`) proceeds as follows:

1. Checks PATH availability and constraints to select a profile, pinning the task protocol, core version and Shepherdr space to the receipt. Live credentials and model access are verified by the target agent.
2. Acquires `<cwd>/.bench-router/dispatch.lock`. Dispatches run serially per cwd.
3. Existing receipts matching `(task_id, round)` branch based on content hash: identical hashes recover existing runs via **collect without retransmission**; divergent hashes trigger `conflict`. Unresolved prior runs block new delegations (`unresolved_run`).
4. Generates a UUID `run_id` and 128-bit nonce, atomically writing the receipt. Selection rationale is recorded in `decision.json`.
5. Translates profile `kind/args` into board configuration (`--agent KIND`, `--model MODEL`, `--effort E`). Non-translatable arguments terminate with `execution_failed`. Atomically writes `input.txt`.
6. Saves submission intent before `herdr-task add br-RUN --prompt-file FILE --folder REPO`, saves the returned `key` as `thread_id` (e.g. `repo#12`), then invokes `start KEY --folder REPO --space SPACE` once. Review is off, merge asks the person, and the caller’s HEAD is pinned with a private `br-base/RUN` branch. A lost add/start response never causes a retry.
7. Reads `herdr-task show KEY --folder REPO --json` and validates task identity and worktree. A finished turn with result.json, or native ready/done, triggers result validation. Questions return `blocked` with `diagnostic_tail`; working/queued tasks return `timed_out`. Missing or changed identities return `delivery_uncertain` without retransmission.

Reaching `completed` ends idle/done task programs through `hc kill` (`release`). Working or blocked agents remain. `resume --cwd CWD --run-id RUN` invokes `herdr-task resume` in the recorded space; `resumed.session_resumed` distinguishes session recovery from Shepherdr’s handoff. Router workers are told not to call native ready/done/accept or open a PR: native ready can remove ignored results or open a PR. Router completion therefore leaves board acceptance to the person; see [Execution and Collection](projects.md#execution-and-collection).

The execution contract appends to the prompt. Agents must write two files to `.bench-router/runs/<run_id>/` inside their assigned worktree. Upon passing validation, the router copies them to `<cwd>/.bench-router/runs/<run_id>/`. The `.bench-router/` directory is registered in `info/exclude` to prevent pollution of board commits:

- `result.md`: Report of findings, changes, verification, and open items (max 10 MiB, non-empty).
- `result.json`: Manifest written once at completion (max 64 KiB).

```json
{"schema_version": "1.0", "run_id": "...", "nonce": "...", "profile_fingerprint": "...",
 "status": "success|partial|fail", "result_file": "result.md",
 "result_sha256": "<sha256 of result.md>",
 "checks": [{"command": "...", "outcome": "passed|failed|not_run", "notes": "..."}]}
```

The router marks `completed` only when:
- run_id, nonce, and profile fingerprint match
- Target files are regular files (not symlinks or references outside the run directory)
- File size, UTF-8 validity, and JSON syntax checks pass
- SHA-256 hash matches `result.md`

`completed` certifies receipt compliance, not task correctness. Substantive results are reflected in `task_outcome` (agent self-report). Orchestrators must review substantive success and record verdicts via `feedback`. Evaluated agents have previously reported `success` despite incorrect code changes.

The run directory preserves `receipt.json`, `decision.json`, `input.txt`, `result.md`, `result.json`, and `feedback.jsonl`. Verify status in Projects using `project` and `thread_id`. Terminating active threads terminates the agent; inspect effects before cleanup.

<a id="병렬-위임과-협업-수준"></a>
<a id="parallel-dispatch-and-collaboration-levels"></a>
## Parallel Dispatch and Collaboration Levels

`parallel --group FILE` binds multiple tasks and execution instances. Group 2.0 accepts task contexts and explicit selections, permitting repeated profiles. Bounded by 8 tasks per group, 16 items total, and `max_parallel` 1–4. Schema 1.0 fanout uses the same vendor-guided policy without automated score rankings.

For each member, the router creates a receipt directory at `<cwd>/.bench-router/groups/<group_id>/members/<label>`, providing receipt and lock isolation. The selected runner receives the original repository and creates the member's single working worktree. Re-running the same group file recovers saved plans and receipts without retransmission. Receipt directories, worktrees, and workers are never provisioned before all selections complete.

Schema 1.0 input structure (illustrative; multiple candidates request upstream selection rather than auto-selecting two):

```json
{"schema_version": "1.0", "group_id": "fix-pager", "cwd": "/home/me/project",
 "isolation": "shared", "fanout": 2, "max_parallel": 4,
 "tasks": [{"schema_version": "1.0", "task_id": "pager", "round": 1,
            "summary": "Fix paginate off-by-one", "prompt": "..."}]}
```

- `cwd` must be the root of a Git repository; tasks do not specify `cwd`. `tasks × fanout ≤ 16`, `fanout` 1–8, `max_parallel` 1–4 (matching shared admission limits).
- Group 1.0 repeats Policy 6 while excluding previously chosen profiles from subsequent comparisons. Depleted candidates return `fanout_reduced`; multiple viable candidates return `decision_unavailable`. Group 2.0 dispatches the explicit selection list with labels `<task_id>-<k>`.
- **The root repository must be trusted by each Agent CLI beforehand.** Untrusted repositories trigger trust prompts during worker launch, pausing in `blocked`. Trusting the root repository covers child worktrees for both Claude and Codex.
- Uncommitted changes do not carry into worktrees (`dirty_base` warning). Member receipt directories provide isolation for router state, while real agent edits commit to runner worktrees (`work/br-<run_id>` for Projects). Comparing, merging, and cleaning up worktrees is managed by the Orchestrator.

| `isolation` | Behavior |
|---|---|
| `isolated` (default) | Worktree isolation only. Agents remain unaware of each other |
| `shared` | Shared scratchpad at `<cwd>/.bench-router/groups/<group_id>/shared/`. Agents write only to their own `<label>.md` and `<label>/` subdirectories and read peer notes to share dead ends, observations, and intermediate results. Because the scratchpad resides outside the worktree, the user’s CLI settings may require approval on writes (`blocked`) |

Execution outputs contain member profiles, `receipt_cwd`, worktrees, branches, and rounds with status, run_id, receipt_path, result_path, task_outcome, delivery_state, and reassignment. Use `receipt_cwd` with `collect`, `tell`, `stop`, `resume`, and `feedback`. Before the runner has made a real space, `worktree` and `branch` are `null`. Results persist in `groups/GROUP/group.json`. All completed returns 0; partial completions or failures return `partial_failure` (16); conflicts return 14. Pre-dispatch incomplete decisions return 17, stale inputs return 14, and empty candidate sets return 13. Uncertain members follow `collect_first`.

<a id="agent-간-통신"></a>
<a id="inter-agent-communication"></a>
### Inter-Agent Communication

The router does not implement multi-agent patterns directly; it provides primitive communication building blocks composed by the Orchestrator.

| Block | Direction | Command |
|---|---|---|
| Task Handoff | Orchestrator → Agent, start | `route` / `parallel`. `--wait-ms 0` returns `timed_out` (in progress) and run_id immediately after dispatch |
| Result Collection | Agent → Orchestrator, end | `collect --cwd --run-id [--wait-ms]`, validates result contracts. Parallel re-runs group file |
| Mid-Run Steering | Orchestrator → Agent, mid-run | `tell` (interactive execution only) |
| Shared State | Agent ↔ Agent, mid-run | `isolation: shared` shared scratchpad |
| Progress & Queries | Agent → Orchestrator, mid-run | `collect` `blocked` state, board diagnostics, shared notes |

Two common orchestration utilities are provided:

| Utility | Command | Behavior |
|---|---|---|
| Multi-run Waiting | `collect --run CWD RUN_ID [--run …] --until any\|all [--wait-ms N]` | Polls runs via `collect`. `any` returns `ok` and `ready` (run_id list) when any run settles or blocks; `all` waits for all. Times out with `timed_out` |
| Cancellation | `stop --cwd CWD [--run-id RUN]` | Invokes board `stop` (or closes workspace in headless mode), logging to `messages.jsonl`. Next `collect` marks `execution_failed` and releases concurrency admission |

Example: In best-of-N, dispatch N attempts with `--wait-ms 0`, observe completion via `collect --run … --until any`, review the winning result, and `stop` remaining runs. Multi-round voting proceeds via new `route` rounds containing previous deliverables.

Member receipt directories reside at `<cwd>/.bench-router/groups/<group_id>/members/<label>`, displayed as `receipt_cwd` in the output. Because each holds only one incomplete run at a time, `tell` can be invoked without `--run-id`.

<a id="비대화형-실행"></a>
<a id="headless-execution"></a>
### Headless Execution

Setting `"execution": "headless"` in the task runs one-shot CLIs instead of interactive board agents. Default is `interactive`.

1. Reuses the local runner’s Git worktree preparation at `<cwd>/.bench-router/worktrees/runs/<run_id>` (branch `br/<run_id>`).
2. Creates a Shepherdr board task and starts its one-shot CLI with `herdr-task start --argv`. A separate core observer updates progress and collects results automatically.
3. Runs `claude -p`, `codex exec`, or `agy -p` with the profile’s model and effort. Prompts come from input.txt; exit codes persist in `runs/<run_id>/exit_code`.
4. `collect` validates the exit code and result contract. Working terminals return `timed_out`; an exited terminal without its exit-code file returns `execution_failed`.

- Supported kinds: claude, codex, agy. Profile args are restricted to model and effort (identical to interactive mode).
- **Executes with permission prompts bypassed** because no interactive user is present (`--dangerously-skip-permissions`, or `--dangerously-bypass-approvals-and-sandbox` in Codex). Restrict to trusted repositories.
- Mid-run messages are rejected (`tell` unsupported). Communication is limited to initial inputs, result contracts, and shared scratchpads.

---

## Testing

```bash
python3 -m unittest test_p0 test_p1 test_p2 test_p3 test_coordination test_codexbar
```

| File | Scope |
|---|---|
| `test_p0.py` | Inputs, metrics, constraints, default evaluation, wiki/facet/evidence, Policy 6 stages, guidelines, public evaluation, upstream selection |
| `test_p1.py` | Ingestion and caching (V11–V18): pagination, last-good fallback, payload hashing, HTTP errors/timeouts, locking, atomic publish, aliases, and cohorting |
| `test_p3.py` | Parallel dispatch (V30–V34): worktree isolation, fanout, shared scratchpads, re-run idempotency (requires git) |
| `test_p2.py` | Delegation (V19–V29): argv handoff, task ID capture, launch failures, pre-submission states, result contracts, path traversal prevention, timeout idempotency, crash recovery, conflict locks |
| `test_coordination.py` | Shared admission limits, path collision prevention, ownership, adoption records, stoppage verification |
| `test_codexbar.py` | Availability, quota, usage metrics, profile discovery fixtures |

Live execution tests use Shepherdr 3.1.14 herdr-task/hc test doubles and real temporary Git worktrees. Historical direct Herdr TUI smoke tests do not certify the new platform. Empirical evidence resides in `docs/evidence/` (herdr help, API schema, skills, claude/codex `--help`).

---

## Verification Status (2026-10-12)

The historical records below reflect direct Herdr execution under legacy policies. As of 2026-10-24, the offline test suite passes 163 of 165 tests (2 skipped); environmental limitations are detailed in [Implementation Status](implementation-status.md). Do not confuse historical 35/35 counts with the current test suite. These records do not validate quality or cost under Policy 6 and Projects live dispatch.

| Item | Result |
|---|---|
| Offline Tests | 35/35 passed |
| AA Live Call | Success (Free tier, index v4.3, 4 pages, 697 models) |
| Arena Live Call | Success (revision `e16f9023…`). During HF outages, failed at 180s timeout, retaining last-good snapshots |
| herdr + Claude Code / Codex Live Delegation | Success. Blocked unresolved runs, zero duplicate transmissions, verified result hashes, clean collect |
| Live Score Comparison between Two Candidates | Selected codex on general/balanced task; reached completed |
| `parallel` Live (2026-10-13; deliberate mode, now removed; fanout 2: claude + codex) | Ran concurrently in two worktrees; both rounds completed; shared notes and voting confirmed (`winner=null`); clean main worktree (~2 min) |
| Benchmark Suite v1 (20 tasks × 2 profiles) | [eval/results/v1.md](../eval/results/v1.md), Cost: [v1-cost.md](../eval/results/v1-cost.md) |

Summary of benchmark suite v1 (single attempt per task; not a statistical proof):

| Policy | Success Rate | API-Equivalent Cost per Success |
|---|---|---|
| Fixed default (claude) | 20/20 | $0.234 |
| Low-cost-first (codex) | 19/20 | $0.070 |
| bench-router | 20/20 | $0.217 |

Simpler tasks caused success rate ceiling effects; bench-router matched default selections in 18 of 20 tasks (12 due to sparse evidence). Costs reflect token counts converted to API list prices, not actual subscription expenditures (`eval/cost.py`).

### Evaluation Tools

```bash
python3 eval/workset.py            # Self-check: initial state fails, reference answers pass
python3 eval/run.py --tag T        # Dispatches live per (task, profile) + hidden checks (session 'breval')
python3 eval/cost.py --tag T       # Aggregates tokens and API-equivalent costs per run
```

---

## Known Limitations

- **Evidence data may have gaps.** Missing AA coding metrics, uncollected manual exact benchmarks, and harness/effort differences are recorded as diagnostics. Missing data is never converted to default selections or treated as a score of zero.
- `cost_tier` values are policy categories, not empirical billing amounts.
- Profile fingerprints do not encode CLI versions (`unknown`).
- Decisions and feedback are preserved as files in run directories rather than SQLite. Execution token consumption is not aggregated within the router (measured only in evaluation tools).
- Remote dispatch (`--machine`), automated agent pools, and embedding classifiers are not implemented. Wait reductions use `--wait-ms` and `collect`; session resumption uses `resume`. Bounded LLM judgments operate via Jev/native decision stages.
- File locks use `fcntl` on Linux/WSL2 and `msvcrt` on Windows. Do not share caches concurrently across native Windows and WSL. Projects live execution requires Linux or WSL2.
- Prompts pass as Herdr argv parameters, visible in local process listings.

## Decisions Changed from Initial Design

| Initial Design | Current Implementation | Rationale |
|---|---|---|
| Result contracts: write `result.json` atomically | "Write once at completion; compute `sha256sum`" | Demanding atomic writes prompted agents to execute helper scripts and `mv`, stalling in approval pauses. The router validates only after agent exit and verifies hashes, making atomic writing unnecessary |
| Store decisions and feedback in SQLite | Files in run directories: `decision.json`, `feedback.jsonl` | Directory files suffice until aggregation queries are required |
| Dependency-free Arena Parquet parsing | Direct Parquet decoding via `pyarrow` | Hugging Face datasets-server `/filter` endpoints suffered 20–60s latencies and frequent 5xx errors, dropping wiki units (2026-10-21). Environments without `pyarrow` fail only Arena refresh, falling back to last-good snapshots |
| Conditional GET (304) | Mark `unchanged` when payload hashes match | AA and HF documentation lack ETag specifications |
| Unbounded refresh retries | 180s global timeout per source (600s for Arena) | Prevents runaway accumulation of requests, retries, and backoff delays |

## Licenses and Attribution

- Arena data: LMArena `leaderboard-dataset`, CC BY 4.0. Recorded in `sources.*.attribution` within snapshots.
- The Model Gap data: `themodelgap.com`, CC BY 4.0.
- AA data: Artificial Analysis. Attribution required when sharing or displaying.
- API credentials must be stored strictly in configuration files (`env`, permissions `chmod 600`), never committed to repositories or exposed in logs.

New Herdr runs include `monitor` and `cleanup` in output. The observer marks the board done and removes clean integrated worktrees, task/base branches and terminals after merge; see [Headless Execution](projects.md#headless-execution). Results and receipts are retained.
