# bench-router

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Policy](https://img.shields.io/badge/Vendor--Guided%20Policy-8-6f42c1)
![Runners](https://img.shields.io/badge/Runners-herdr%20%7C%20herdr--tui%20%7C%20local%20%7C%20external-2ea44f)
![Platform](https://img.shields.io/badge/Live%20Dispatch-Linux%20%7C%20WSL2-FCC624?logo=linux&logoColor=black)

**Select and run AI coding-agent profiles for bounded tasks using verbatim vendor documentation and side-by-side public benchmark evidence.**

Coding agents (`claude`, `codex`, `agy`, or custom API executors) expose distinct models, reasoning efforts, and execution trade-offs. `bench-router` filters out ineligible or quota-exhausted profiles, checks official vendor model/effort guides, presents comparable benchmark observations without inventing composite scores, dispatches the chosen agent in an isolated Git worktree, and verifies output integrity (`result.md` + `result.json` + SHA-256).

<p align="center">
  <img src="docs/assets/terminal-demo.svg" alt="bench-router Policy 8 evaluation, selection, and isolated dispatch demo" width="860">
</p>

---

## System Architecture

<p align="center">
  <img src="docs/assets/architecture.svg" alt="bench-router System Architecture: Orchestrator, CLI Core, Quota & Slot Guard, Offline Snapshot & Guides, Cheap Decision Provider, Runner Adapter, Isolated Git Worktree, and Verified Receipts" width="100%">
</p>

| Actor | Role |
|---|---|
| **Orchestrator** | Decomposes tasks (`task.json`), breaks ties among suitable profiles (`select`), reviews git branches/artifacts, and records final correctness (`feedback`). |
| **`bench-router`** | Enforces hard limits & quota reserves, runs Policy 8 vendor/benchmark evaluation, guards concurrency (max 4 active runs), and validates result schemas + SHA-256 hashes. |
| **Decision Provider** | Answers short, bounded multiple-choice questions on a cheap model (`flash` / `haiku` / `gpt-6-luna` via native `bench-decider`, or optional Jev API). |
| **Runner & Agent CLI** | Executes the selected profile (`herdr`, `herdr-tui`, `local`, or `external`) inside an isolated Git worktree and writes `result.md` + `result.json`. |

> [!NOTE]
> **Offline, Reproducible Routing**
> Benchmark data is never fetched during `evaluate`, `select`, or `route`. Run `bench-router refresh` on demand (or on a cron/systemd timer) to publish a local `snapshot.json` and `index.json`; routing reads strictly from local files.

---

## How Selection Works (Policy 8)

`bench-router` never collapses heterogeneous benchmarks into a weighted-sum magic number. Instead, it narrows configured **profiles** (CLI + model + effort) through auditable stages:

<p align="center">
  <img src="docs/assets/routing-workflow.svg" alt="Vendor-Guided Profile Selection (Policy 8): Filter hard limits and quota, analyze task and verbatim vendor guides, grade benchmark directness blindly, and dispatch or hand tie-breaking to Orchestrator" width="100%">
</p>

1. **Filter Hard Limits & Quota (`--preflight`)** — Drops disabled profiles, profiles exceeding `max_cost_tier` or missing capabilities/context, and profiles failing CLI availability, CodexBar/CodeBurn 5% quota reserve, or required model credits. If `task.json` pins one model and effort via `profile_filter`, routing dispatches immediately (`user_specified`).
2. **Task Analysis (`analysis`)** — A cheap decider classifies task facets (`task:repo_coding`, `lang:ko`, …), requirement clarity, reasoning depth, autonomy, and deliverable polish. Keyword/extension matches serve only as tentative hints.
3. **Vendor Guidance (`guidance`)** — Queries each eligible vendor's verbatim, dated model/effort documentation in parallel (never mixing rules across Anthropic, OpenAI, and Google). Matching profiles become `documented`; other settings become `alternative`; unlisted models remain `provisional`.
4. **Blind Benchmark Grading (`benchmark`)** — Looks up comparable observations from `snapshot.json` + `index.json` (with one-level parent fallback on `task` facets). Seeing only task requirements and benchmark descriptions — **never model names or scores** — the decider assigns a 4-way directness grade (`direct`, `one_step_indirect`, `two_steps_indirect`, `not_applicable`). `bench-router` also reports an informational `certainty` level (`high` to `very_low`).
5. **Final Choice** — If exactly one suitable candidate remains without pending conditions, `route` selects it automatically. When multiple candidates fit, `bench-router` returns side-by-side winners, gaps, and diagnostics (`exit 17`) so the Orchestrator makes the explicit call via `select`.

Full protocol, replay digests, and schema details: **[Vendor-Guided Routing Policy](docs/vendor-guided-routing.md)** · **[Orchestrator Integration](docs/orchestrator.md)**.

---

## Installation

Choose the mode that matches how you invoke `bench-router`:

| Mode | Best For | Decision Packets (`exit 17`) | Setup |
|---|---|---|---|
| **Agent Skill Mode** *(Recommended)* | Delegating from Claude Code, Codex, or Antigravity | Handled automatically via native `bench-decider` subagent or `bench-router-decide` | `mise run install` |
| **Direct CLI Mode** | Custom orchestrators, scripts, or manual benchmark inspection | Answered via `--state-dir` (`--answer N=FILE`) or `--decision-response` | `bench-router` CLI |

### Quick Install (`mise`, `uv`, Node)

Both the CLI and the global Agent Skill share `~/.config/bench-router/` (profiles, aliases, env) and `~/.cache/bench-router/` (snapshots, compiled wiki index):

```bash
git clone https://github.com/hjlim4u/bench-router ~/bench-router && cd ~/bench-router
mise install && mise run setup   # venv, CodexBar, 12 default profiles, aliases, initial public data
mise run install                 # editable CLI on PATH + global Agent Skill (claude-code, codex, antigravity)
bench-router status
```

After `git pull`, rerun `mise run install` so the copied global Skill instructions stay in sync with the editable CLI. Add `.bench-router/` to your global gitignore.

<details>
<summary><b>Alternative installs (plain <code>uv</code> + <code>npx</code>, or without a local clone)</b></summary>

```bash
# A. From a local clone without mise
uv tool install --force --editable "$PWD"
bench-router init && bench-router refresh --source mg
npx -y skills add "$PWD" -g -a claude-code codex antigravity -y
cp -L skills/bench-router/references/agents/* ~/.agents/skills/bench-router/references/agents/
mkdir -p ~/.claude/agents && cp -L skills/bench-router/references/agents/claude.md ~/.claude/agents/bench-decider.md
mkdir -p ~/.gemini/config/agents && cp -L skills/bench-router/references/agents/antigravity.md ~/.gemini/config/agents/bench-decider.md
mkdir -p ~/.codex/agents && cp -L skills/bench-router/references/agents/codex.toml ~/.codex/agents/bench-decider.toml

# B. Without a clone (uses pre-compiled bench_router/index.json)
uv tool install git+https://github.com/hjlim4u/bench-router.git
npx skills add hjlim4u/bench-router -g -a claude-code codex antigravity -y
bench-router init && bench-router refresh --source mg
```

In B, the skill installer skips the bundled `bench-decider` definitions. For Claude Code, copy the repository's `.claude/agents/bench-decider.md` to `~/.claude/agents/bench-decider.md`. For Antigravity, copy its `.agents/agents/bench-decider.md` to `~/.gemini/config/agents/bench-decider.md`. For Codex, copy its `.codex/agents/bench-decider.toml` to `~/.codex/agents/bench-decider.toml`.

If `bench-router` is not on `PATH`, run `uv tool update-shell` and restart your shell.

</details>

### Prerequisites Overview

| Requirement | Needed For | Notes |
|---|---|---|
| **Python 3.11+** | Everything | Core routing/evaluation uses stdlib; `pyarrow` is installed with the package for Arena Parquet refreshes. |
| **`profiles.toml` & `aliases.toml`** | Routing & evaluation | `bench-router init` installs **12 ready-to-run profiles** (Claude 5.5/5.2, GPT-6.2/6, Gemini 4), `aliases.toml`, and a `0600` `env` template without overwriting existing files. |
| **CodexBar** *(or CodeBurn)* | `evaluate --preflight` & live runs | Verifies model quota (5% reserve) and credits before paid decisions ([docs/codexbar.md](docs/codexbar.md)). Installed on Linux by `mise run setup`. |
| **Target Agent CLIs** | `herdr`, `herdr-tui`, `local` | `claude`, `codex`, `agy` authenticated with the target repo trusted. Not needed for `external`. |
| **Shepherdr 3.x + `hc` ≥ 0.1.17** | `--runner herdr` only | Linux/WSL2 board worktrees, permission pauses (`blocked`), `tell`, and `resume` ([docs/projects.md](docs/projects.md)). |
| **Optional API Keys** | AA refresh / Jev decider | Put `ARTIFICIAL_ANALYSIS_API_KEY` or `TYPESAFE_API_KEY` in `~/.config/bench-router/env` (`chmod 600`). Public Model Gap & LMArena refreshes and native `bench-decider` subagents need **no keys**. |

---

## Quick Start

### 1. Refresh Benchmark Data & Inspect Evidence

```bash
# Public benchmark sources (no API key required)
bench-router refresh --source mg
bench-router refresh --source arena

# Refresh all configured sources when ARTIFICIAL_ANALYSIS_API_KEY is set in ~/.config/bench-router/env
bench-router refresh
bench-router status

# Generate a sample task for the current git repo and inspect offline evidence
sed "s|/ABSOLUTE/PATH/TO/SMOKE_PROJECT|$PWD|" examples/task.synthetic.json > task.json
bench-router evidence --task task.json --format table
bench-router explain --task task.json
```

### 2. Evaluate, Select, and Dispatch (`--state-dir` Workflow)

Passing `--state-dir DIR` (one directory per task and round) keeps full assessment/request JSON files on disk while printing compact summaries to stdout:

```bash
# 1. Start evaluation (prints compact view; writes pending packets to state/request-*.json on exit 17)
bench-router evaluate --preflight --format 3 --task task.json --host codex --state-dir state/

# 2. Replay bounded decider replies until status is "ok"
bench-router evaluate --preflight --format 3 --task task.json --host codex --state-dir state/ \
  --answer 0=reply-0.json --decider-model gpt-6-luna

# 3. Record the Orchestrator's profile choice (--accept-provisional for alternative/provisional profiles)
bench-router select --state-dir state/ --profile codex-astra-medium \
  --policy-id caller --policy-version 1 --reason "Matches repo coding guide and SWE-bench lead"

# 4. Validate (--dry-run) or dispatch into an isolated git worktree
bench-router route --task task.json --state-dir state/ --dry-run
bench-router --runner local route --task task.json --state-dir state/
```

> [!TIP]
> **Pinning a Model or Vendor Quickly**
> When the user already names a model, effort, or vendor, set `profile_filter` in `task.json` (e.g. `{"include": {"model": ["gemini-4-carbon"], "effort": ["high"]}}`) to skip unnecessary decision stages, or pass `--profile PROFILE` on `route` for an explicit manual override.

### 3. Observe, Steer, and Record Feedback

```bash
bench-router collect --cwd "$PWD" --run-id <RUN_ID> --wait-ms 30000     # Observe/collect without re-prompting
bench-router tell --cwd "$PWD" --run-id <RUN_ID> --message "Focus on…"  # Steer a live interactive run
bench-router feedback --cwd "$PWD" --run-id <RUN_ID> --outcome success  # Record verified task outcome
bench-router prune --cwd "$PWD" --dry-run                               # Inspect clean worktrees ready for cleanup
```

<details>
<summary><b>Sample I/O: <code>task.json</code>, <code>evidence --format table</code>, and <code>result.json</code></b></summary>

#### `task.json` ([`examples/task.synthetic.json`](examples/task.synthetic.json))
```json
{
  "schema_version": "1.0",
  "task_id": "synthetic-smoke-001",
  "round": 1,
  "summary": "Create a short design note in the provided result directory and return the execution manifest.",
  "prompt": "Synthetic smoke test. Do not modify repository code; write a concise design note in the result directory complying with bench-router result contracts.",
  "cwd": "/ABSOLUTE/PATH/TO/SMOKE_PROJECT",
  "context_files": [],
  "constraints": {
    "max_cost_tier": "high",
    "min_context_tokens": 0,
    "local_only": false,
    "timeout_ms": 900000,
    "required_capabilities": ["filesystem_write"]
  },
  "priority": "balanced",
  "exclude_profiles": []
}
```

#### `evidence --task task.json --format table`
```text
task synthetic-smoke-001 r1 · snapshot 3fbd7f55 · wiki 9a1c4e20
facets: agent_signal:bash_reliability(rule), lang:ko(rule), task:coding(orchestrator)
units (order = exact matches before parent fallback, then task type matches, then other facet matches, then profiles with a score; not a ranking):
 1 mg:swe_bench_verified [pass@1, verified meaningful_gap=True trust_grade=A] Gives an agent a real closed GitHub issue · task:coding · entities/benchmarks/mg/swe-bench-verified.md
 2 arena:text_style_control/coding [bt_score, verified] Coding prompts in Text Arena · task:coding · entities/benchmarks/lmarena-text.md
profiles (raw pPERCENTILE effort; effort≠profile effort means a different effort was measured; — none; * stale source):
 claude-opus-medium (medium): 1=0.72 p92 high≠medium · 2=1412 p95 medium
 codex-astra-medium (medium): 1=0.74 p94 medium · 2=—
```

#### Agent `result.json` ([`examples/result.synthetic.json`](examples/result.synthetic.json))
```json
{
  "schema_version": "1.0",
  "run_id": "r-synthetic-001",
  "nonce": "000102030405060708090a0b0c0d0e0f",
  "profile_fingerprint": "synthetic-profile-fingerprint-not-live",
  "status": "partial",
  "result_file": "result.synthetic.md",
  "result_sha256": "6d1c04f6c831ed0642ab3f24deeac58393cb26de555d13b4c53bbf9ad04d5858",
  "checks": [
    {
      "command": "actual API/herdr smoke",
      "outcome": "not_run",
      "notes": "Format validation fixture, not live execution evidence"
    }
  ]
}
```

</details>

---

<a id="runners-herdr-optional"></a>
## Runners (Herdr Optional)

Select the live execution backend via global `--runner auto|herdr|herdr-tui|local|acp|external` (or `BENCH_ROUTER_RUNNER`, default `auto`). `auto` picks `herdr` when `herdr-task` and `hc` are on `PATH`; otherwise `local` for headless tasks and `acp` for interactive ones (a parallel group with any interactive task uses `acp`). Every run binds its runner in `receipt.json` so `collect` and `stop` always recover through the original backend.

| Runner | Requirements | Execution Mode | Capabilities |
|---|---|---|---|
| **`herdr`** | Shepherdr 3.x, `hc` ≥ 0.1.17, Agent CLI | Board worktree + observer (`interactive` or `headless`) | Permission pauses (`blocked`), `tell`, `resume`, `herdr-task ready` handoff ([docs/projects.md](docs/projects.md)). |
| **`herdr-tui`** | `herdr` TUI ≥ 0.9.2 (server running), Agent CLI | Dedicated Herdr TUI workspace pane (`interactive` or `headless`) | Live human visibility, `blocked` detection, `tell` on interactive runs; closes workspace on completion (no `resume`). |
| **`local`** | Agent CLI only | Detached one-shot subprocess (`claude -p`, `codex exec`, `agy -p`) | `"execution": "headless"` tasks only; `--notify-codex` completion hook; `stop` terminates process (no `tell`/`resume`). |
| **`acp`** | `agy`, or `npx` for the latest Claude/Codex ACP adapters (override with `BENCH_ROUTER_ACP_CLAUDE` / `BENCH_ROUTER_ACP_CODEX` in the environment or `~/.config/bench-router/env`; check with `bench-router acp-check`); Agent CLI login | Detached host process holding one Agent Client Protocol session (`interactive` or `headless`) | Model/effort as session options; headless runs approve permissions, interactive runs report a request as `blocked` for `answer --option`; `tell` queues a follow-up turn of the same session while the run is live, and `cancel` ends the current turn so that turn starts now; `resume` reopens a settled run's session for more `tell`s; `route --fork-from` starts a new run from a settled run's branch and a fork of its session; `stop` terminates host and agent. |
| **`external`** | None | Router prepares worktree + prompt and returns `handed_off` (`exit 11`) | Caller runs its own API/host Agent tool, writes `result.md` + `result.json` to `invocation.result_dir`, then runs `collect`. |

Task `cwd` must be the root of a Git repository with at least one commit. Uncommitted changes in `cwd` are not copied into agent worktrees.

---

## CLI Cheat Sheet & Operational Boundaries

| Command | Purpose |
|---|---|
| `init` / `profiles discover [--merge\|--force]` | Provision default `profiles.toml`, `aliases.toml`, and `env`, or scan locally installed CLI models. |
| `refresh [--source SRC]` / `status` | Fetch benchmark sources into the local snapshot or inspect cache age, failures, and unmatched models. |
| `wiki facets` / `wiki compile [--check]` | List taggable task/domain/language facets or recompile `wiki/` pages into `index.json`. |
| `evidence` / `explain` / `prompt-guidance` | View per-profile benchmark tables, human-readable routing diagnostics, or verbatim vendor prompting guides. |
| `evaluate` → `select` → `route` | Assess candidates (`--format 3 --state-dir`), bind an upstream selection, and validate (`--dry-run`) or dispatch. |
| `parallel --group group.json` | Fan out multiple tasks or best-of-N profiles across isolated worktrees (`isolated` or `shared` scratchpad). |
| `collect` / `tell` / `stop` / `resume` / `prune` | Recover single or multi-run (`--run CWD ID --until any\|all`) state, message/stop/reopen runs, or prune merged worktrees. |
| `feedback` / `coordination` | Record verified task outcomes (`success\|partial\|fail`) or inspect/release shared 4-slot admission locks. |

- **Receipt Compliance ≠ Task Correctness**: `status: "completed"` certifies that `result.md` and `result.json` match the schema, nonce, and SHA-256 digest — substantive code verification remains the Orchestrator's responsibility via `feedback`.
- **Deduplication & Concurrency**: Re-submitting the same `(cwd, task_id, round)` recovers the existing receipt instead of re-prompting. Across repositories, at most **4 active runs** execute concurrently; release stuck slots only after confirming worker exit (`coordination release --key KEY --confirmed-stopped --note "..."`).

---

## Testing

The offline test suite runs without network access, API keys, or live Herdr services:

```bash
mise run test
# or directly with Python's standard library test runner:
python3 -m unittest test_p0 test_p1 test_p2 test_p3 test_coordination test_codexbar test_usage test_evidence_policy test_board test_codex_notify
```

---

## Further Reading

| Document | Scope |
|---|---|
| [docs/reference.md](docs/reference.md) | Complete CLI flags, exit codes, `profiles.toml` / `aliases.toml` schemas, parallel groups, and result contracts |
| [docs/vendor-guided-routing.md](docs/vendor-guided-routing.md) | Policy 8 specification: staged decision packets, 4-way benchmark relevance grades, certainty, and proxy rules |
| [docs/orchestrator.md](docs/orchestrator.md) · [docs/routing-contracts.md](docs/routing-contracts.md) | Upstream Orchestrator integration, `--state-dir` / response envelopes, and JSON schemas |
| [docs/projects.md](docs/projects.md) · [docs/shepherdr-switch.md](docs/shepherdr-switch.md) | Shepherdr 3.1/3.2 setup, session/core binding, companion TUI, and migration gotchas |
| [docs/codexbar.md](docs/codexbar.md) · [docs/usage-provider-boundary.md](docs/usage-provider-boundary.md) | CodexBar & CodeBurn quota/credit preflight, 5% reserve policy, and account binding |
| [docs/execution-boundary.md](docs/execution-boundary.md) | Herdr-optional architecture: `local` / `external` runners and caller-owned schema 2.0 profiles |
| [skills/bench-router/SKILL.md](skills/bench-router/SKILL.md) · [decision.md](skills/bench-router/references/decision.md) | Multi-agent Skill workflow, completion hooks, `bench-decider`, and [model catalog refresh](skills/bench-router/references/model-refresh.md) |
| [wiki/AGENTS.md](wiki/AGENTS.md) · [00_START_HERE.md](00_START_HERE.md) | Benchmark wiki schema (`wiki/`) and numbered architectural design specifications (`00`–`06`) |

## Licenses and Attribution

- **LMArena**: `leaderboard-dataset`, CC BY 4.0.
- **The Model Gap**: `themodelgap.com`, CC BY 4.0.
- **Artificial Analysis**: `artificialanalysis.ai` (attribution required when displaying or sharing).
- Keep API credentials strictly in `~/.config/bench-router/env` (`chmod 600`) or environment variables; never commit secrets to Git.
