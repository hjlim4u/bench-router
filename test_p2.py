"""P2 검증 V19–V29 (06 문서). Shepherdr 3.1.14 / hc CLI 형식을 따르는 fake.
실행: python3 -m unittest -v test_p2"""
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace

from bench_router import coordination, runners
from bench_router import herdr as hd
from bench_router import lifecycle
from bench_router import routing as r
from test_p0 import MAPPING, config, profile, guided_reply, guided_responses, NOW


SPIKE = Path(__file__).parent / "fixtures/shepherdr-cli/v3.2.19"  # subset of docs/evidence/shepherdr-cli (not tracked)


def which(name):
    return f"/usr/bin/{name}"


REAL_SLEEP = __import__("time").sleep


def cleanup_temp(tmp):
    for attempt in range(5):
        try:
            tmp.cleanup()
            return
        except OSError as e:
            if getattr(e, "winerror", None) != 145 or attempt == 4:
                raise
            REAL_SLEEP(0.05)


def git_repo(path):
    """Shepherdr worktrees need git repositories: a top-level repo with one commit."""
    git = ["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(git[:3] + ["init", "-q"], check=True)
    subprocess.run(git + ["commit", "-q", "--allow-empty", "-m", "init"], check=True)


def projects_environment(case, base):
    case.enterContext(patch.dict(os.environ, {"BENCH_ROUTER_HERDR_SESSION": "default", "HC_SESSION": "",
                                            "SHEPHERDR_SESSION": "", "XDG_STATE_HOME": str(Path(base) / "state"),
                                            "BENCH_ROUTER_COORDINATION_DIR": str(Path(base) / "admission")}))
    case.enterContext(patch.object(hd, "probe_profiles", side_effect=lambda profiles, which=hd.shutil.which:
                                  {p["id"]: hd.probe(p, which) for p in profiles}))
    # No real waiting in offline state-transition tests.
    import itertools
    from types import SimpleNamespace
    ticks = itertools.count()
    case.enterContext(patch.object(hd, "time", SimpleNamespace(monotonic=lambda: next(ticks), sleep=lambda _: None)))


class FakeProjects:
    """Shepherdr 3.1.14 herdr-task and hc JSON contracts, with real isolated git worktrees."""

    def __init__(self, prompt_error=None, after_status="idle", on_prompt=None, profiles=None):
        self.calls, self.prompts, self.kwargs, self.adds, self.ws_cwds = [], [], [], [], []
        self.prompt_error, self.on_prompt, self.status = prompt_error, on_prompt, after_status
        self.profiles = profiles or {}
        self.version, self.core_version = "1", "hc 0.1.18"
        self.tasks, self.gone, self.pending, self.updates, self.detail_updates = {}, False, False, {}, {}
        self.panes, self.closed, self.pane_error = {}, [], None
        self.tells, self.tell_error = [], None
        self.runs, self.reports, self.on_run = [], [], None
        self.stopped = set()
        self.add_error, self.start_error, self.mode = None, None, "worktree"
        self.lock = __import__("threading").Lock()

    def _ok(self, obj):
        return subprocess.CompletedProcess([], 0, json.dumps(obj), "")

    def worktree_of(self, prompt):
        return next(t["worktree"] for t in self.tasks.values() if t["prompt"] == prompt)

    def _row(self, t):
        state, status, needs, why = {"idle": ("ready", "ready", None, None),
            "working": ("running", "working", None, None),
            "blocked": ("running", "needs", "asks", "approval or question: command not found")}[self.status]
        if not t.get("started"):
            state, status, needs = "todo", "todo", None
        if self.pending:
            state, status, needs = "queued", "queued", None
        if self.gone or t["key"] in self.stopped:
            state, status, needs, why = "running", "needs", "stopped", "Agent stopped"
        live = [{"address": p["address"], "status": "idle" if self.status == "idle" else self.status}
                for p in self.panes.values() if p.get("task") == t["key"]]
        return {**t, "state": state, "status": status, "needs": needs, "why": why, "live": live,
                **self.updates, **self.detail_updates}

    def _terminal_address(self, t):
        return f"t{t['id']}"

    def _pane(self, t):
        self.panes[t["key"]] = {"address": self._terminal_address(t), "cwd": t["worktree"], "agent": t["agent"],
                                "task": t["key"], "labels": {"herdr.task": t["key"]}, "state": "live"}

    def _core(self, argv):
        self.calls.append(["hc", *argv[:2]])
        if argv == ["--version"]:
            return subprocess.CompletedProcess([], 0, self.core_version + "\n", "")
        if argv == ["server", "status", "--json"]:
            return self._ok({"core": {"id": "fake-core"}})
        if self.pane_error:
            return subprocess.CompletedProcess([], 1, "", self.pane_error)
        if argv[0] == "ls":
            label = argv[argv.index("--label") + 1]
            value = label.split("=", 1)[1]
            panes = [p for p in self.panes.values() if p.get("task") == value or p.get("run") == value]
            return self._ok({"terminals": [{**p, "status": {"state": self.status}} for p in panes]})
        if argv[0] == "run" and "bench_router.lifecycle" in argv:
            return self._ok({"address": "observer"})
        if argv[0] == "run":
            script = argv[-1]
            self.runs.append(shlex.join(["sh", "-c", script]))
            wt = argv[argv.index("--cwd") + 1]
            address = f"h{len(self.runs)}"
            self.panes[address] = {"address": address, "cwd": wt, "agent": None, "state": "live",
                                   "run": argv[argv.index("--label") + 1].split("=", 1)[1]}
            if self.on_run:
                self.on_run(self, self.runs[-1])
            return self._ok({"address": address})
        if argv[0] == "get":
            pane = next((p for p in self.panes.values() if p["address"] == argv[1]), None)
            if pane is None:
                return subprocess.CompletedProcess(argv, 3, "", (SPIKE / "stop/get_after_rm.err").read_text())
            return self._ok(pane)
        if argv[0] in ("keep", "rm"):
            return self._ok({"ok": True})
        if argv[0] == "kill":
            self.closed.append(argv[1])
            for key, p in list(self.panes.items()):
                if p["address"] == argv[1]:
                    if p.get("task"):
                        self.stopped.add(p["task"])
                    del self.panes[key]
            return self._ok({"ok": True})
        if argv[0] == "send":
            if self.tell_error:
                raise subprocess.TimeoutExpired(argv, 15)
            self.tells.append((argv[1], argv[2]))
            return self._ok({"ok": True})
        raise AssertionError(argv)

    def __call__(self, cmd, **kw):
        assert kw["shell"] is False
        if cmd[0] == hd.HERDR_BIN:
            return self._core(cmd[1:])
        assert cmd[0] == hd.PROJECTS_BIN
        argv = cmd[1:]
        self.kwargs.append((argv[0], kw))
        self.calls.append(argv[:2])
        if argv == ["--version"]:
            return subprocess.CompletedProcess(cmd, 0, self.version + "\n", "")
        if argv == ["--help"]:
            modern = getattr(self, "board_session", "default") != "default"
            return subprocess.CompletedProcess(cmd, 0, "{add,start,stop}" if modern else "{add,start}", "")
        if argv[0] == "add":
            with self.lock:
                n = len(self.tasks) + 1
                key = f"repo#{n}"
                self.tasks[key] = {"id": n, "key": key, "ref": f"REPO-{n}", "mode": self.mode,
                    "title": argv[1], "prompt": Path(argv[argv.index("--prompt-file") + 1]).read_text(),
                    "folder": argv[argv.index("--folder") + 1], "worktree": None,
                    "branch": argv[argv.index("--branch") + 1], "agent": argv[argv.index("--agent") + 1]}
                self.adds.append(argv)
            if self.add_error:
                raise subprocess.TimeoutExpired(cmd, 15)
            return self._ok(self._row(self.tasks[key]))
        if argv[0] == "start":
            t = self.tasks[argv[1]]
            t["argv"] = json.loads(argv[argv.index("--argv") + 1]) if "--argv" in argv else [t["agent"]]
            if self.pending and getattr(self, "queue_only", False):
                return self._ok(self._row(t))
            repo, branch = t["folder"], t["branch"]
            wt = Path(repo) / ".bench-router" / "wt" / t["title"]
            base = next(a[a.index("--base") + 1] for a in self.adds if a[1] == t["title"])
            subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "-b", branch, str(wt), base],
                           check=True, capture_output=True)
            with self.lock:
                t.update(worktree=str(wt), started=True)
                self._pane(t)
                self.prompts.append(t["prompt"])
                self.ws_cwds.append(repo)
            if "--argv" in argv and t["argv"][:2] == ["sh", "-c"]:
                self.runs.append(shlex.join(t["argv"]))
                if self.on_run:
                    self.on_run(self, self.runs[-1])
            if self.on_prompt:
                self.on_prompt(self, t["prompt"])
            if self.prompt_error or self.start_error:
                raise subprocess.TimeoutExpired(cmd, 15)
            return self._ok({**self._row(t), "terminal": self._terminal_address(t)})
        if argv[0] == "resume":
            t = self.tasks[argv[1]]
            t["resumed_argv"] = list(t["argv"])
            self._pane(t)
            self.stopped.discard(t["key"])
            return self._ok({**self._row(t), "terminal": self._terminal_address(t), "resumed": True})
        if argv[0] in ("ready", "done"):
            return self._ok({**self._row(self.tasks[argv[1]]), "state": argv[0]})
        if argv[0] == "status":
            return self._ok({"ok": True})
        if argv[0] == "reopen":
            t = self.tasks[argv[1]]
            self.pending = False
            t["started"] = False
            return self._ok(self._row(t))
        if argv[0] == "list":
            return self._ok({"tasks": [self._row(t) for t in self.tasks.values()]})
        if argv[0] == "show":
            return self._ok(self._row(self.tasks[argv[1]]))
        raise AssertionError(argv)


class FakeSessionProjects(FakeProjects):
    """The board launches in its own session. Each core session can own a different t1."""

    def __init__(self, board_session="default", hc_session=None, **kw):
        super().__init__(**kw)
        self.board_session = board_session
        self.hc_session = hc_session
        self.sessions = {board_session: self.panes}
        self.commands = []
        self.acknowledge_kill = False
        self.reject_start = False

    def _terminal_address(self, t):
        return "t1"

    def add_unrelated_terminal(self, session):
        pane = {"address": "t1", "task": "other#1", "state": "live"}
        self.sessions[session] = {pane["task"]: pane}
        return pane

    def __call__(self, cmd, **kw):
        exe, op = cmd[:2]
        requested_session = kw.get("env", os.environ).get("HC_SESSION") or "default"
        if exe == hd.HERDR_BIN:
            session = self.hc_session or requested_session
            self.commands.append((session, tuple(cmd)))
            if op == "--version":
                return super().__call__(cmd, **kw)  # The client version is available without a running session.
            panes = self.sessions.get(session)
            if panes is None:
                return subprocess.CompletedProcess(cmd, 1, "", f"core session {session!r} is unavailable")
            if op == "ls" and "--label" not in cmd and not self.pane_error:
                return self._ok({"terminals": list(panes.values())})
            if op == "kill" and self.acknowledge_kill:
                return self._ok({"ok": True})
            with patch.object(self, "panes", panes):
                return super().__call__(cmd, **kw)

        self.commands.append((self.board_session, tuple(cmd)))
        if op == "start" and self.reject_start:
            return subprocess.CompletedProcess(cmd, 1, "", f"core session {requested_session!r} rejected by board")
        return super().__call__(cmd, **kw)

    def mutations(self):
        reads = {"--version", "--help", "server", "show", "status", "list", "ls", "get"}
        return [(session, cmd) for session, cmd in self.commands if cmd[1] not in reads]


class ObserverClock:
    def __init__(self, deadline_at, remaining):
        self.start = datetime.fromisoformat(deadline_at) - timedelta(seconds=remaining)
        self.elapsed = 0.0

    def now(self):
        return self.start + timedelta(seconds=self.elapsed)

    def monotonic(self):
        return self.elapsed

    def sleep(self, seconds):
        self.elapsed += seconds


class FakeTui(FakeProjects):
    """herdr 0.9.5 TUI CLI shapes seen live (workspace create, pane run/get, workspace close), one real sh per pane.
    Like herdr, a pane outlives its CLI until its workspace closes, and closing it hangs up what still runs."""

    def __init__(self, run_error=None):
        super().__init__()
        self.procs, self.ws_closed, self.typed, self.run_error, self.close_fail = {}, [], [], run_error, 0
        self.socket = "/home/u/.config/herdr/herdr.sock"
        self.version, self.terminal = "0.9.5", "term_1"
        self.waits = []
        self.agents, self.agent_status, self.agent_prompts, self.prompt_calls = {}, "idle", [], 0
        self.completion_seq = None  # set by finish(): herdr marks an idle transition that ended real work
        self.start_error = self.prompt_error = self.on_agent_prompt = self.last_prompt_cmd = None
        self.screen = "Quick safety check: Is this a project you trust?"

    def restart(self):
        """herdr server restart: processes die, panes come back under the same ids as new shells (new terminal)."""
        for proc in self.procs.values():
            if proc:
                os.killpg(proc.pid, 9)
                proc.wait()
        self.procs = dict.fromkeys(self.procs)
        self.terminal += "-restored"
        self.agent_status, self.completion_seq = "idle", None  # a resumed conversation, no finished turn

    def finish(self, status="done"):
        self.agent_status, self.completion_seq = status, (self.completion_seq or 0) + 1

    def __call__(self, cmd, **kw):
        if cmd[0] != hd.TUI_BIN:
            return super().__call__(cmd, **kw)
        op, arg = cmd[1:3], (cmd[3] if len(cmd) > 3 else None)
        if op == ["status", "server"]:
            return subprocess.CompletedProcess(cmd, 0, f"status: running\nversion: {self.version}\nsocket: {self.socket}\n", "")
        if op == ["workspace", "create"]:
            w = f"w{len(self.ws_closed) + len(self.procs) + 1}x{len(self.runs)}"
            self.runs.append(cmd)
            return self._ok({"result": {"workspace": {"workspace_id": w},
                                        "root_pane": {"pane_id": f"{w}:p1", "terminal_id": self.terminal}}})
        if op == ["pane", "run"]:
            if self.run_error:
                return subprocess.CompletedProcess(cmd, 1, "", self.run_error)
            self.typed.append(cmd[4])
            self.procs[arg] = subprocess.Popen(["sh", "-c", cmd[4]], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                               stderr=subprocess.DEVNULL, start_new_session=True)
            return subprocess.CompletedProcess(cmd, 0, "", "")  # herdr 0.9.5 prints nothing here
        if op == ["agent", "start"]:
            if self.start_error:
                return subprocess.CompletedProcess(cmd, 1, "", self.start_error)
            self.agents[arg] = cmd
            return self._ok({"result": {"agent": {"name": arg, "agent_status": "idle"}}})
        if op == ["agent", "prompt"]:
            self.prompt_calls += 1
            self.last_prompt_cmd = cmd
            if self.on_agent_prompt:
                self.on_agent_prompt()
            if self.prompt_error or self.agent_status == "blocked":
                return subprocess.CompletedProcess(cmd, 1, "", self.prompt_error or '{"error":{"code":"agent_blocked"}}')
            self.agent_prompts.append((arg, cmd[4]))
            if "--wait" in cmd:  # herdr returns once it saw the turn; without --wait it still reads idle for a while
                self.agent_status = "working"
            return self._ok({"result": {"agent": {"name": arg, "agent_status": self.agent_status}}})
        if op == ["agent", "get"]:
            if arg not in self.agents:
                return subprocess.CompletedProcess(cmd, 1, "", '{"error":{"code":"agent_not_found"}}')
            agent = {"name": arg, "agent_status": self.agent_status, "terminal_id": self.terminal}
            if self.completion_seq is not None:
                agent["completion_seq"] = self.completion_seq
            return self._ok({"result": {"agent": agent}})
        if op == ["agent", "wait"]:
            self.waits.append(cmd)
            until = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--until"]
            if arg in self.agents and self.agent_status in until:
                return self._ok({"result": {"agent": {"name": arg, "agent_status": self.agent_status,
                                                      "terminal_id": self.terminal,
                                                      **({"completion_seq": self.completion_seq}
                                                         if self.completion_seq is not None else {})}}})
            return subprocess.CompletedProcess(cmd, 1, "", '{"error":{"code":"timeout"}}')
        if op == ["pane", "wait-output"]:
            self.waits.append(cmd)
            proc = self.procs.get(arg)
            try:  # like herdr: returns once the CLI printed its end marker, or at the timeout
                proc.wait(timeout=int(cmd[cmd.index("--timeout") + 1]) / 1000)
                return self._ok({"result": {"matched_line": "bench-router-exited"}})
            except (AttributeError, subprocess.TimeoutExpired):
                return subprocess.CompletedProcess(cmd, 1, "", '{"error":{"code":"timeout"}}')
        if op == ["agent", "read"]:
            return subprocess.CompletedProcess(cmd, 0, self.screen, "")
        if op == ["pane", "get"]:
            if arg not in self.procs:
                return subprocess.CompletedProcess(cmd, 1, "", '{"error":{"code":"pane_not_found"}}')
            return self._ok({"result": {"pane": {"pane_id": arg, "terminal_id": self.terminal}}})
        if op == ["workspace", "close"]:
            if self.close_fail:
                self.close_fail -= 1
                return subprocess.CompletedProcess(cmd, 1, "", '{"error":{"code":"server_busy"}}')
            if arg in self.ws_closed:
                return subprocess.CompletedProcess(cmd, 1, "", '{"error":{"code":"workspace_not_found"}}')
            self.ws_closed.append(arg)
            self.agents = {n: c for n, c in self.agents.items() if f"{arg}:" not in " ".join(c)}
            for pane in [p for p in self.procs if p.startswith(arg + ":")]:
                proc = self.procs.pop(pane)
                if proc is None:
                    continue
                try:
                    os.killpg(proc.pid, 1)  # SIGHUP, as a closed terminal does
                except ProcessLookupError:
                    pass
                proc.wait()
            return self._ok({"result": {"type": "ok"}})
        raise AssertionError(cmd)


def result_dir(fake, prompt):
    rel = re.search(r"결과 디렉터리\(현재 worktree 기준 상대 경로\): (.+)", prompt).group(1)
    return Path(fake.worktree_of(prompt)) / rel


def headless_cli(exit_code=0, result=True):
    """Stand-in for `herdr pane run`: what the typed one-shot CLI would leave behind."""
    def act(fake, cmd):
        script = shlex.split(cmd)[2]
        wt = shlex.split(script.split(" && ")[0].removeprefix("{ "))[1]
        rd = Path(re.search(r"cat (\S+)/input\.txt", script).group(1))
        if wt == ".":
            wt = fake.worktree_of((rd / "input.txt").read_text("utf-8"))
        if result:
            write_result()(SimpleNamespace(worktree_of=lambda prompt: wt), (rd / "input.txt").read_text("utf-8"))
        (rd / "exit_code").write_text(f"{exit_code}\n", "utf-8")
    return act


def write_result(status="success", nonce=None, body="# 결과\n작업 완료\n", sha=None, run_id=None):
    def act(fake, prompt):
        rd = result_dir(fake, prompt)
        rd.mkdir(parents=True, exist_ok=True)
        m = {"schema_version": "1.0", "run_id": run_id or re.search(r"실행 식별자: (\S+)", prompt).group(1),
             "nonce": nonce or re.search(r"검증 토큰: (\S+)", prompt).group(1),
             "profile_fingerprint": re.search(r"프로필 지문: (\S+)", prompt).group(1), "status": status,
             "result_file": "result.md", "checks": [{"command": "true", "outcome": "passed", "notes": ""}]}
        (rd / "result.md").write_bytes(body.encode("utf-8"))
        m["result_sha256"] = sha or hashlib.sha256(body.encode()).hexdigest()
        (rd / "result.json").write_text(json.dumps(m), "utf-8")
    return act


class P2(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        state = tempfile.TemporaryDirectory()
        self.addCleanup(cleanup_temp, state)
        projects_environment(self, state.name)
        self.cwd = os.path.realpath(self.tmp.name)
        git_repo(self.cwd)
        self.cfg = config([profile("a", kind="claude", executable="claude", args=["--model", "m", "--effort", "high"])])

    def tearDown(self):
        cleanup_temp(self.tmp)

    def task(self, **kw):
        raw = {"schema_version": "1.0", "task_id": "t1", "round": 1, "summary": "s", "prompt": "do the thing",
               "cwd": self.cwd,
               "constraints": {"timeout_ms": 5000}}
        raw.update(kw)
        return r.validate_task(raw)

    def run_(self, fake, t=None, w=which, **kw):
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        return hd.dispatch(t or self.task(), self.cfg, MAPPING, None, [], session="default", runner=fake, which=w,
                           profile_id="a", selection_mode="orchestrator_pinned", **kw)

    def receipt(self, out):
        return json.loads(Path(out["receipt_path"]).read_text("utf-8"))

    def watch_(self, out, runner, clock):
        collect_run = hd.collect_run
        statuses = []

        def collect_offline(*args, **kw):
            if len(statuses) == 3 or "execution_failed" in statuses:
                self.fail(f"observer kept polling at {clock.elapsed}s after {statuses}")
            result = collect_run(*args, **kw)
            statuses.append(result["status"])
            return result

        with patch.object(hd, "collect_run", side_effect=collect_offline), \
             patch.object(hd, "time", clock), patch.object(hd, "_now", clock.now), \
             patch.object(lifecycle, "time", clock), patch.object(lifecycle, "subprocess",
                 SimpleNamespace(run=runner, TimeoutExpired=subprocess.TimeoutExpired)):
            lifecycle.watch(self.cwd, out["run_id"])

    def test_v99_discovery_uses_native_models_without_usage_queries(self):
        def runner(cmd, **kw):
            self.assertEqual(cmd, ["agy", "models"])
            return SimpleNamespace(returncode=0, stdout="gemini-4-argon-high\tGemini 4 Argon (High)\n"
                                   "gemini-3-5-flash-lite-minimal\tGemini 3.5 Flash Lite (Minimal)\n"
                                   "gemini-4-ultra\tGemini 4 Ultra\n", stderr="")
        profiles = hd.discover_profiles(which=lambda name: None if name == "claude" else "/usr/bin/tool", runner=runner,
                                        codex_cache=Path(self.tmp.name) / "missing.json", claude_models=[])
        # minimal is a Gemini level; an Ultra product name is not split into a model and an effort
        self.assertEqual([p["id"] for p in profiles], ["agy-gemini-3-5-flash-lite-minimal", "agy-gemini-4-argon-high"])
        self.assertEqual(r.load_profiles(self._write_profiles(profiles))["profile"], profiles)

    def test_v108_discovers_unused_models_from_codex_cache_and_claude_guidance(self):
        cache = Path(self.tmp.name) / "models_cache.json"
        cache.write_text(json.dumps({"models": [
            {"slug": "gpt-6-astra", "visibility": "list", "supported_reasoning_levels": [{"effort": "low"}, {"effort": "ultra"}]},
            {"slug": "gpt-6.1-sol", "visibility": "list", "supported_reasoning_levels": [{"effort": "medium"}],
             "context_window": 500000},
            {"slug": "codex-auto-review", "visibility": "hide", "supported_reasoning_levels": [{"effort": "low"}]}]}), "utf-8")
        def runner(cmd, **kw):
            if cmd[0] == "claude":
                return SimpleNamespace(returncode=0, stdout="  --effort <level>  Effort level (low, max)\n", stderr="")
            rows = [{"provider": "codex", "model": "gpt-6.1-sol"}, {"provider": "claude", "model": "claude-opus-5-5"}]
            return SimpleNamespace(returncode=0 if cmd[0] != "agy" else 1, stdout=json.dumps(rows), stderr="")
        profiles = hd.discover_profiles(which=lambda name: "/usr/bin/tool", runner=runner, codex_cache=cache,
                                        claude_models=["claude-haiku-5-5", "claude-opus-5-5"])
        by_id = {p["id"]: p for p in profiles}
        self.assertEqual(sorted(by_id), ["claude-haiku-5-5-low", "claude-haiku-5-5-max",
                                         "claude-opus-5-5-low", "claude-opus-5-5-max",
                                         "codex-gpt-6-1-sol-medium", "codex-gpt-6-astra-low", "codex-gpt-6-astra-ultra"])
        # the cache's own efforts replace the default list; hidden internal models are not registered
        self.assertEqual(by_id["codex-gpt-6-1-sol-medium"]["config_revision"], "codex-models-cache")
        self.assertEqual(by_id["claude-haiku-5-5-max"]["args"], ["--model", "claude-haiku-5-5", "--effort", "max"])
        self.assertEqual(by_id["claude-opus-5-5-low"]["config_revision"], "claude-guidance")
        # the cache's context window passes through; without one it stays unknown (0), never guessed
        self.assertEqual((by_id["codex-gpt-6-1-sol-medium"]["context_tokens"], by_id["codex-gpt-6-astra-low"]["context_tokens"],
                          by_id["claude-opus-5-5-low"]["context_tokens"]), (500000, 0, 0))
        self.assertEqual(hd.codex_models(Path(self.tmp.name) / "missing.json"), {})

    def test_v97b_long_model_names_keep_distinct_effort_ids(self):
        runner = lambda cmd, **kw: SimpleNamespace(returncode=0 if cmd[0] == "claude" else 1, stderr="",
                                                   stdout="  --effort <level>  Effort level (low, medium, max)\n")
        profiles = hd.discover_profiles(which=lambda name: "/usr/bin/tool", runner=runner,
                                        codex_cache=Path(self.tmp.name) / "none.json", claude_models=["claude-" + "x" * 45])
        ids = [p["id"] for p in profiles]
        self.assertEqual((len(ids), len(set(ids))), (len(profiles), len(profiles)))
        self.assertTrue(len(profiles) > 1 and all(len(i) <= 48 for i in ids))

    def test_v118_discover_merge_appends_missing_profiles_priced_from_aa(self):
        import io
        import sqlite3
        from bench_router import cli
        base = Path(self.tmp.name)
        config_dir, cache_dir = base / "config", base / "cache"
        config_dir.mkdir()
        cache_dir.mkdir()
        db = sqlite3.connect(cache_dir / "bench-router.db")
        db.executescript("CREATE TABLE sources(id TEXT, current_snapshot TEXT); CREATE TABLE snapshots(id TEXT, payload TEXT);"
                         "INSERT INTO sources VALUES ('aa', 's1');")
        rows = [{"slug": "claude-fable-5-2-high", "pricing": {"price_1m_output_tokens": 40}},
                {"slug": "claude-haiku-5-5", "pricing": {"price_1m_output_tokens": 0.5}},
                {"slug": "claude-sonnet-5-5", "pricing": {"price_1m_output_tokens": 0}}]  # 0 = unpriced
        db.execute("INSERT INTO snapshots VALUES ('s1', ?)", (json.dumps({"pages": [{"data": rows}]}),))
        db.commit()
        db.close()
        existing = [{**profile("claude-haiku-5-5-low", "medium"), "kind": "claude", "model_id": "claude-haiku-5-5",
                     "reasoning_effort": "low"},
                    {**profile("claude-opus-4-8-low", "medium"), "kind": "claude", "model_id": "claude-opus-4-8",
                     "reasoning_effort": "low"}]
        path = config_dir / "profiles.toml"
        path.write_text("# hand-tuned\n" + hd.profiles_toml(existing), "utf-8")
        before = path.read_text("utf-8")
        runner = lambda cmd, **kw: SimpleNamespace(returncode=0 if cmd[0] == "claude" else 1, stderr="",
                                                   stdout="  --effort <level>  Effort level (low, high)\n")
        real = hd.discover_profiles
        fake = lambda **kw: real(which=lambda name: "/usr/bin/tool", runner=runner, codex_cache=base / "none.json",
                                 claude_models=["claude-fable-5-2", "claude-haiku-5-5", "claude-sonnet-5-5"], **kw)
        argv = ["--config-dir", str(config_dir), "--cache-dir", str(cache_dir), "profiles", "discover"]
        with patch.object(hd, "discover_profiles", side_effect=fake):
            with patch("sys.stdout", io.StringIO()):
                self.assertNotEqual(cli.main(argv), 0)  # an existing file still needs --merge or --force
            with patch("sys.stdout", io.StringIO()) as out:
                self.assertEqual(cli.main(argv + ["--merge"]), 0)
        self.assertTrue(path.read_text("utf-8").startswith(before))
        self.assertEqual(json.loads(out.getvalue())["not_discovered"], ["claude-opus-4-8-low"])  # reported, kept
        tiers = {p["id"]: p["cost_tier"] for p in r.load_profiles(path)["profile"]}
        self.assertEqual(tiers, {"claude-haiku-5-5-low": "medium",  # existing entry kept, not re-priced or duplicated
                                 "claude-opus-4-8-low": "medium",
                                 "claude-haiku-5-5-high": "low",
                                 "claude-fable-5-2-low": "high", "claude-fable-5-2-high": "high",
                                 "claude-sonnet-5-5-low": "high", "claude-sonnet-5-5-high": "high"})

    def test_v282_discover_merge_syncs_codex_context_and_inherits_for_new_efforts(self):
        import io
        from bench_router import cli
        def entry(pid, kind, model, effort, context):
            return {**profile(pid), "kind": kind, "executable": kind, "model_id": model, "reasoning_effort": effort,
                    "context_tokens": context}
        old = [entry("sol", "codex", "gpt-6-sol", "low", 500000), entry("gone", "codex", "gpt-5", "low", 400000),
               entry("unlisted", "codex", "gpt-6-luna", "low", 300000),  # the catalog has no window for it
               entry("opus", "claude", "claude-opus-5-6", "medium", 1000000),
               entry("opus-unset", "claude", "claude-opus-5-6", "low", 0)]
        path = self._write_profiles(old)
        text = path.read_text("utf-8").replace("context_tokens = 500000", "context_tokens = 500_000  # mine")
        path.write_text(text, "utf-8")
        found = [entry("sol-new", "codex", "gpt-6-sol", "low", 272000), entry("luna-new", "codex", "gpt-6-luna", "low", 0),
                 entry("opus-high", "claude", "claude-opus-5-6", "high", 0),
                 entry("agy-opus-high", "agy", "claude-opus-5-6", "high", 0)]  # another CLI may cap the same model
        def merge(found):
            with patch.object(hd, "discover_profiles", return_value=[dict(p) for p in found]), \
                    patch("sys.stdout", io.StringIO()) as out:
                code = cli.main(["--config-dir", self.tmp.name, "--cache-dir", self.tmp.name, "profiles", "discover", "--merge"])
            return code, json.loads(out.getvalue())
        code, res = merge(found[:2])  # nothing to append: the window alone is still written
        self.assertEqual((code, res["profiles"], res["context_tokens"]),
                         (0, [], [{"profile": "sol", "from": 500000, "to": 272000}]))
        self.assertEqual(path.read_text("utf-8"), text.replace("500_000  # mine", "272000  # mine"))
        self.assertEqual(merge(found)[1]["context_tokens"], [])
        self.assertEqual({p["id"]: p["context_tokens"] for p in r.load_profiles(path)["profile"]},
                         {"sol": 272000, "gone": 400000, "unlisted": 300000, "opus": 1000000, "opus-unset": 0,
                          "opus-high": 1000000, "agy-opus-high": 0})
        # a look-alike line inside a string value would change too: refuse and leave the file alone
        tricky = text.replace('config_revision = "', 'config_revision = """\ncontext_tokens = 1\n""" #', 1)
        path.write_text(tricky, "utf-8")
        self.assertEqual(merge(found)[1]["error"]["code"], "validation")
        self.assertEqual(path.read_text("utf-8"), tricky)

    def _write_profiles(self, profiles):
        path = Path(self.tmp.name) / "profiles.toml"
        path.write_text(hd.profiles_toml(profiles), "utf-8")
        return path

    def test_v98_external_selection_dispatch_and_receipt_first_recovery(self):
        from bench_router import decision
        self.cfg = config([*self.cfg["profile"], profile("b")])
        self.cfg["profile"][0].update(kind="claude", executable="claude")
        t = self.task()
        def evaluate(response=None):
            return decision.evaluate(t, self.cfg, MAPPING, None, [], NOW, host="codex", env={}, response=response)
        assessment = evaluate(guided_responses(evaluate(), evaluate, "__tie__"))
        self.assertIsNone(assessment["recommendation"]["profile"])
        self.assertIn("upstream_selection_required", assessment["recommendation"]["diagnostics"])
        selection = decision.bind(assessment, "b", {"id": "team", "version": "1"}, "specialist", True)
        fake = FakeProjects(on_prompt=write_result(), profiles={p["id"]: p for p in self.cfg["profile"]})
        def dispatch(which=which):
            return hd.dispatch(t, self.cfg, MAPPING, None, [], session="default", runner=fake, which=which,
                               selection=selection, decision_options={"host": "codex", "env": {}})
        blocked = dispatch(lambda name: None if name == "codex" else which(name))
        self.assertEqual((blocked["status"], fake.prompts), ("no_eligible_profile", []))
        self.assertIn({"profile": "b", "reasons": ["executable_not_found"]}, blocked["excluded"])
        out = dispatch(lambda name: None if name == "claude" else which(name))
        self.assertEqual((out["status"], out["selected"]["profile"], out["selection"]["schema_version"]),
                     ("completed", "b", "6.0"))
        with patch.object(decision, "load_guidelines", side_effect=AssertionError("must collect saved run")):
            again = dispatch()
        self.assertEqual((again["run_id"], len(fake.prompts)), (out["run_id"], 1))

    def test_v76_guided_live_preflight_and_receipt_first_recovery(self):
        from bench_router import decision
        fake = FakeProjects(on_prompt=write_result())
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        opts = {"host": "codex", "env": {}}
        pending = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], session="default", runner=fake,
                              which=which, decision_options=opts)
        self.assertEqual((pending["status"], fake.calls), ("decision_required", []))
        self.assertFalse((Path(self.cwd) / ".bench-router").exists())
        response = guided_responses(pending, lambda response: r.route(
            self.task(), self.cfg, MAPPING, None, [], NOW, host="codex", env={}, response=response), "a")
        first = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], session="default", runner=fake,
                            which=which, decision_options={**opts, "response": response})
        self.assertEqual((first["status"], first["selection"]["schema_version"]), ("completed", "5.0"))
        with patch.object(decision, "load_guidelines", side_effect=AssertionError("must recover without new choice")):
            again = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], session="default", runner=fake,
                                which=which, decision_options=opts)
        self.assertEqual((again["reused_receipt"], len(fake.prompts)), (True, 1))

    @patch("bench_router.herdr._now", return_value=NOW)
    def test_v35_pinned_profile_replay_and_retry_guidance(self, _now):
        self.cfg = config([*self.cfg["profile"], profile("b", kind="claude", executable="claude")])
        fake = FakeProjects(on_prompt=write_result())
        context = {"schema_version": "1.0", "profiles": {"a": {
            "estimated_input_tokens": 1000, "estimated_output_tokens": 1000,
            "price": {"input_usd_per_million_tokens": 1, "output_usd_per_million_tokens": 2,
                      "source": "test", "as_of": "2026-10-11T00:00:00+00:00"}}}}
        first = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], runner=fake, which=which,
                            profile_id="a", context=context, selection_mode="orchestrator_pinned")
        self.assertEqual((first["status"], first["selection_mode"], first["reassignment"]),
                         ("completed", "orchestrator_pinned", "review_result"))
        self.assertEqual((first["selection"], first["warnings"][-1]["code"]),
                         ({"source": "unrecorded"}, "selection_unrecorded"))
        repriced = {**context, "profiles": {"a": {**context["profiles"]["a"],
                    "price": {**context["profiles"]["a"]["price"], "output_usd_per_million_tokens": 4}}}}
        replay = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], runner=fake, which=which,
                             profile_id="a", context=repriced, selection_mode="orchestrator_pinned")
        self.assertEqual(replay["context_hash"], first["context_hash"])
        self.assertEqual(replay["candidates"][0]["context_facts"]["estimated_cost_usd"], 0.003)
        conflict = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], runner=fake, which=which,
                               profile_id="b", selection_mode="orchestrator_pinned")
        self.assertEqual((conflict["status"], len(fake.prompts)), ("conflict", 1))
        self.assertEqual(conflict["warnings"][-1]["code"], "profile_round_conflict")

    def test_v39_selection_record_digest_and_round_reuse(self):
        fake = FakeProjects(on_prompt=write_result())
        context = {"schema_version": "2.0", "profiles": {"a": {"metrics": {
            "cost.estimated_usd": {"value": 0.01, "unit": "usd", "source": "quote@1"}}}}}
        digest = r.evaluate(self.task(), self.cfg, MAPPING, None, [], hd._now(), context=context)["assessment_digest"]
        sel = r.validate_selection({"schema_version": "2.0", "profile": "a", "assessment_digest": digest,
                                    "policy": {"id": "orch-cheapest", "version": "4"}, "reason": "lowest quote"})
        go = lambda t, s, cfg=None: hd.dispatch(t, cfg or self.cfg, MAPPING, None, [], runner=fake, which=which,
                                                context=context, selection=s, selection_mode="orchestrator_pinned")
        first = go(self.task(), sel)
        self.assertEqual((first["status"], first["selection"]["policy"]["id"]), ("completed", "orch-cheapest"))
        self.assertNotIn("assessment", first)
        decision = json.loads((Path(first["receipt_path"]).parent / "decision.json").read_text("utf-8"))
        self.assertEqual((decision["selection"], decision["assessment"]["assessment_digest"]),
                         (first["selection"], digest))
        self.assertTrue(all(x["passed"] for x in decision["assessment"]["candidates"][0]["constraints"]))
        # 같은 round: 다른 선택 근거여도 최초 실행 회수, 재전송 없음
        again = go(self.task(), {**sel, "reason": "changed my mind"})
        self.assertEqual((again["reused_receipt"], len(fake.prompts)), (True, 1))
        self.assertEqual(again["warnings"][-1]["code"], "selection_differs_from_recorded")
        # 평가 후 설정 변경: 새 round라도 옛 digest로는 실행 안 함
        changed = config([*self.cfg["profile"], profile("b", kind="claude", executable="claude")])
        stale = go(self.task(round=2), sel, changed)
        self.assertEqual((stale["status"], stale["selected"], len(fake.prompts)), ("stale_assessment", None, 1))
        self.assertNotEqual(stale["assessment_digest"], digest)
        for bad in ({**sel, "assessment_digest": "x"}, {**sel, "policy": {"id": "p"}}, {k: sel[k] for k in sel if k != "reason"}):
            with self.subTest(bad=bad), self.assertRaises(r.InputError):
                r.validate_selection(bad)

    def test_v19_prompt_is_argv_not_shell(self):
        evil = "x $(touch /tmp/pwned) `id`; rm -rf ~\n\"quoted\" 'single' \\ & | > <"
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake, self.task(prompt=evil))
        self.assertEqual(out["status"], "completed")
        self.assertTrue(fake.prompts[0].startswith(evil))
        self.assertFalse(Path("/tmp/pwned").exists())
        self.assertTrue(all(k["shell"] is False for _, k in fake.kwargs))

    def test_v20_uses_returned_ids_and_one_run_settings(self):
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake)
        t = fake.tasks["repo#1"]
        self.assertEqual((out["thread_id"], out["worktree"], out["branch"]), ("repo#1", t["worktree"], t["branch"]))
        add = fake.adds[0]
        self.assertEqual(add[1], "br-" + out["run_id"])
        self.assertEqual(add[add.index("--agent") + 1:add.index("--agent") + 6],
                         ["claude", "--model", "m", "--effort", "high"])
        self.assertNotIn("--delegate", add)
        self.assertIn("review=off", add)
        self.assertIn("merge=ask me first", add)
        self.assertNotIn("--worker.access", add)
        self.assertIn("--prompt-file", add)
        self.assertTrue(Path(out["result_path"]).is_relative_to(self.cwd))  # copied next to the receipt

    def test_completed_agent_is_released_then_resumed(self):
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake)
        self.assertEqual((out["status"], fake.closed), ("completed", ["t1"]))
        self.assertEqual(out["release"]["terminals"], [{"terminal_id": "t1", "agent": "claude"}])
        res = hd.resume_run(self.cwd, out["run_id"], runner=fake)
        self.assertEqual((res["resumed"]["terminal_id"], res["resumed"]["session_resumed"]), ("t1", True))
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")
        self.assertEqual(fake.closed, ["t1"])  # a resumed session is never closed again by the router
        self.assertEqual(len(fake.prompts), 1)  # resume sends nothing

    def test_completed_receipt_without_core_id_stays_readable(self):
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake)
        rc = self.receipt(out)
        rc["project_binding"].pop("core_id", None)  # written before T5 recorded the core identity
        hd.save(rc)
        path = Path(out["receipt_path"])
        before = path.read_bytes()
        fake.closed.clear()
        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((got["status"], got["task_outcome"]), ("completed", "success"))
        self.assertEqual(path.read_bytes(), before)  # a finished record is never rewritten as uncertain
        self.assertEqual(fake.closed, [])

    def test_poll_near_deadline_keeps_call_budget(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        fake.kwargs.clear()
        res = hd.collect_run(self.cwd, out["run_id"], 1, runner=fake)  # the wait ends before the poll returns
        self.assertEqual(res["status"], "timed_out")  # still working, not delivery_uncertain
        self.assertEqual({kw["timeout"] for cmd, kw in fake.kwargs if cmd == "show"}, {hd.OBSERVE_FLOOR_S})

    def test_wait_zero_returns_after_submission(self):
        fake = FakeProjects(after_status="working", on_prompt=write_result())
        out = self.run_(fake, wait_ms=0)
        self.assertEqual((out["status"], len(fake.adds), out["thread_id"]), ("timed_out", 1, "repo#1"))
        self.assertFalse([c for c in fake.calls if c[:1] == ["list"]])  # returned without waiting on the board
        fake.status = "idle"
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")

    def test_tell_refuses_task_finished_on_board(self):
        fake = FakeProjects(after_status="working", on_prompt=write_result())
        out = self.run_(fake, wait_ms=0)
        fake.status = "idle"  # the agent finished (approval) but nobody collected yet: the receipt still says timed_out
        with self.assertRaisesRegex(r.InputError, "finished on the board"):
            hd.tell_run(self.cwd, out["run_id"], "late", runner=fake)
        self.assertEqual(fake.tells, [])

    def test_headless_runs_one_shot_cli_in_a_pane(self):
        fake = FakeProjects()
        fake.on_run = headless_cli()
        out = self.run_(fake, self.task(execution="headless"))
        self.assertEqual((out["status"], out["task_outcome"]), ("completed", "success"), out)
        self.assertEqual(len(fake.adds), 1)  # headless has a tracked board task
        cmd = shlex.split(fake.runs[0])[2]
        self.assertIn("claude -p --model m --effort high --dangerously-skip-permissions", cmd)
        self.assertNotIn("do the thing", cmd)  # the prompt reaches the CLI from input.txt only
        log = Path(hd.load_receipt(self.cwd, out["run_id"])["run_dir"]) / "output.log"
        self.assertTrue(cmd.endswith(f"2>&1 | tee {shlex.quote(str(log))}"), cmd)
        self.assertEqual((fake.reports, len(fake.closed)), ([], 1))
        with self.assertRaisesRegex(r.InputError, "headless"):
            hd.tell_run(self.cwd, out["run_id"], "hi", runner=fake)
        fake.calls.clear()
        with self.assertRaisesRegex(r.InputError, "headless"):
            hd.resume_run(self.cwd, out["run_id"], runner=fake)
        self.assertFalse(any(c[0] == "resume" for c in fake.calls))

    def test_headless_running_then_pane_closed_is_failure(self):
        fake = FakeProjects()  # no exit_code yet: the CLI is still running
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        self.assertEqual(out["status"], "timed_out")
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "timed_out")
        fake.panes.clear()  # hc get now reports rc 3 not_found
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "execution_failed")

    def test_headless_failing_cli_without_result(self):
        fake = FakeProjects()
        fake.on_run = headless_cli(exit_code=1, result=False)
        self.assertEqual(self.run_(fake, self.task(execution="headless"))["status"], "execution_failed")
        self.cfg["profile"][0]["args"] = ["--weird"]  # nothing headless can express
        out = self.run_(fake, self.task(task_id="t2", execution="headless"))
        self.assertEqual((out["status"], len(fake.runs)), ("execution_failed", 1))
        agy = hd.headless_argv(profile("g", kind="agy", args=["--model", "gemini-3.8-flash-low"]))
        self.assertEqual(agy[-1], "-p")  # agy -p consumes the next argument as the prompt

    def test_stop_ends_live_runs_and_frees_the_workspace(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake, wait_ms=0)
        self.assertEqual(hd.stop_run(self.cwd, None, runner=fake)["status"], "stop_sent")  # board stop
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "execution_failed")
        with self.assertRaisesRegex(r.InputError, "already settled"):
            hd.stop_run(self.cwd, out["run_id"], runner=fake)
        hl = self.run_(fake, self.task(task_id="t2", execution="headless"), wait_ms=0)  # the stop freed the cwd
        self.assertEqual(hl["status"], "timed_out", hl)
        hd.stop_run(self.cwd, hl["run_id"], runner=fake)  # headless: closes its whole workspace
        self.assertEqual(hd.collect_run(self.cwd, hl["run_id"], 0, runner=fake)["status"], "execution_failed")
        log = [json.loads(x)["state"] for x in Path(hl["receipt_path"]).with_name("messages.jsonl").read_text().splitlines()]
        self.assertEqual(log, ["stop_attempted", "stop_sent"])

    def test_collect_many_any_then_all(self):
        other = tempfile.TemporaryDirectory()
        self.addCleanup(cleanup_temp, other)
        cwd2 = os.path.realpath(other.name)
        git_repo(cwd2)
        fake = FakeProjects(after_status="working", on_prompt=write_result())
        a = self.run_(fake, wait_ms=0)
        b = self.run_(fake, self.task(cwd=cwd2, execution="headless"), wait_ms=0)  # no exit_code: still running
        runs = [(self.cwd, a["run_id"]), (cwd2, b["run_id"])]
        self.assertEqual(hd.collect_many(runs, 0, "any", runner=fake)["status"], "timed_out")
        fake.status = "idle"  # a finishes on the board
        res = hd.collect_many(runs, 0, "any", runner=fake)
        self.assertEqual((res["status"], res["ready"]), ("ok", [a["run_id"]]))
        self.assertEqual([x["status"] for x in res["runs"]], ["completed", "timed_out"])
        self.assertEqual(hd.collect_many(runs, 0, "all", runner=fake)["status"], "timed_out")  # b still running

    def test_tell_relays_explicit_message(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        self.assertEqual(out["status"], "timed_out")
        res = hd.tell_run(self.cwd, None, "use the v2 API", runner=fake)  # the only live run under cwd
        self.assertEqual((res["status"], fake.tells), ("sent", [("t1", "use the v2 API")]))
        log = [json.loads(x) for x in Path(res["messages_path"]).read_text("utf-8").splitlines()]
        self.assertEqual([x["state"] for x in log], ["attempted", "sent"])
        self.assertEqual(log[0]["text"], "use the v2 API")
        fake.tell_error = True
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "again", runner=fake)["status"], "delivery_uncertain")
        with self.assertRaises(r.InputError):
            hd.tell_run(self.cwd, out["run_id"], "x" * (hd.MAX_PROMPT_ARG_BYTES + 1), runner=fake)
        rc = self.receipt(out)
        rc["status"] = "completed"
        hd.save(rc)
        with self.assertRaisesRegex(r.InputError, "settled"):  # tell on a finished task would start a new agent
            hd.tell_run(self.cwd, out["run_id"], "late", runner=fake)
        with self.assertRaisesRegex(r.InputError, "0 unsettled"):
            hd.tell_run(self.cwd, None, "late", runner=fake)
        rc["resumed"] = {"at": "t"}
        hd.save(rc)
        fake.tell_error = None
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "after resume", runner=fake)["status"], "sent")

    def test_only_settled_completed_agents_are_released(self):
        for i, (status, kw) in enumerate((("working", {}), ("blocked", {}), ("idle", {"on_prompt": None}))):
            fake = FakeProjects(after_status=status, **kw)
            out = self.run_(fake, self.task(task_id=f"r{i}"))
            self.assertNotEqual(out["status"], "completed")
            self.assertEqual(fake.closed, [], status)
            from bench_router import coordination
            coordination.resolve(out["coordination_key"], "inspected")
            for rc in hd.receipts(self.cwd):  # settle the cwd for the next case
                rc["status"] = "execution_failed"
                hd.save(rc)

    def test_release_failure_keeps_result_and_retries(self):
        fake = FakeProjects(on_prompt=write_result())
        original_core = fake._core
        # The first ls checks the newly started terminal. Fail the later release.
        checks = iter((False, True))
        def core(argv):
            if argv[0] == "ls" and next(checks, False):
                fake.pane_error = "herdr server not running"
            return original_core(argv)
        fake._core = core
        out = self.run_(fake)
        self.assertEqual((out["status"], out["release"], fake.closed), ("completed", None, []))
        fake.pane_error = None
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["release"]["terminals"][0]["terminal_id"], "t1")

    def test_v21_inexpressible_profile_sends_nothing(self):
        self.cfg = config([profile("a", kind="claude", executable="claude", args=["--add-dir", "/x"])])
        fake = FakeProjects()
        out = self.run_(fake)
        self.assertEqual((out["status"], out["delivery_state"], fake.prompts), ("execution_failed", "not_attempted", []))
        missing = self.run_(FakeProjects(), self.task(task_id="missing"), w=lambda _: None)
        self.assertEqual(missing["excluded"], [{"profile": "a", "reasons": ["executable_not_found"]}])

    def test_v111_caller_owned_profile_is_not_dispatched(self):
        api = {k: v for k, v in profile("a").items() if k not in r.EXECUTION_KEYS}
        self.cfg = {"schema_version": "2.0", "profile": [api]}
        fake = FakeProjects()
        out = self.run_(fake)
        self.assertEqual(out["excluded"], [{"profile": "a", "reasons": ["unsupported_execution_profile"]}])
        self.assertEqual((fake.prompts, hd.receipts(self.cwd)), ([], []))
        ext = self.run_(fake, backend=hd.EXTERNAL_BACKEND)  # the caller owns its execution
        self.assertEqual((ext["status"], ext["invocation"]["argv"]), ("handed_off", None))
        def missing(*a, **kw):
            raise FileNotFoundError("herdr-projects")
        with self.assertRaisesRegex(r.InputError, "--dry-run"):
            hd.project_binding(runner=missing)

    def test_v112_external_runner_hands_off_and_collects(self):
        fake = FakeProjects()
        out = self.run_(fake, w=lambda _: None, backend=hd.EXTERNAL_BACKEND)  # the caller owns availability
        inv = out["invocation"]
        self.assertEqual((out["status"], out["reassignment"], out["backend"], fake.prompts),
                         ("handed_off", "collect_first", hd.EXTERNAL_BACKEND, []))
        from bench_router import cli
        self.assertEqual(cli.EXIT["handed_off"], 11)
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0)["status"], "handed_off")
        write_result()(SimpleNamespace(worktree_of=lambda _: inv["cwd"]), Path(inv["prompt_path"]).read_text("utf-8"))
        done = hd.collect_run(self.cwd, out["run_id"], 0)
        self.assertEqual((done["status"], done["task_outcome"]), ("completed", "success"))
        again = self.run_(fake, backend=hd.LOCAL_BACKEND)  # a recorded run keeps its backend and is never resent
        self.assertEqual((again["status"], again["reused_receipt"], again["backend"]), ("completed", True, hd.EXTERNAL_BACKEND))
        out = self.run_(fake, self.task(task_id="t2"), backend=hd.EXTERNAL_BACKEND, wait_ms=0)
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"])["status"], "stop_sent")
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0)["status"], "execution_failed")

    def test_v112b_external_stop_yields_to_a_running_collect(self):
        out = self.run_(FakeProjects(), w=lambda _: None, backend=hd.EXTERNAL_BACKEND)
        with hd.dispatch_lock(self.cwd):
            res = hd.stop_run(self.cwd, out["run_id"])
        self.assertEqual(res["status"], "conflict")
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"])["status"], "stop_sent")

    def test_v113_local_runner_runs_a_subprocess(self):
        self.enterContext(patch.object(hd, "time", time))  # a real process needs real waiting
        writer = (f"import os, sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); from test_p2 import write_result; "
                  "from types import SimpleNamespace; write_result()(SimpleNamespace(worktree_of=lambda _: os.getcwd()), sys.argv[1])")
        cases = (([sys.executable, "-c", writer], "completed", "0"), (["sh", "-c", "exit 3", "x"], "execution_failed", "3"))
        for i, (argv, status, code) in enumerate(cases):
            with patch.object(hd, "headless_argv", return_value=argv):
                out = self.run_(FakeProjects(), self.task(task_id=f"t{i}", execution="headless"), backend=hd.LOCAL_BACKEND)
            self.assertEqual((out["status"], self.receipt(out)["exit_code"]), (status, code), out["last_observation"])
        with patch.object(hd, "headless_argv", return_value=["sh", "-c", "exec sleep 30"]):
            out = self.run_(FakeProjects(), self.task(task_id="slow", execution="headless"), backend=hd.LOCAL_BACKEND, wait_ms=0)
        self.assertEqual(out["status"], "timed_out")
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"])["status"], "stop_sent")
        for _ in range(50):  # SIGTERM is asynchronous
            res = hd.collect_run(self.cwd, out["run_id"], 0)
            if res["status"] != "timed_out":
                break
            time.sleep(0.1)
        self.assertEqual((res["status"], self.receipt(res)["process_exited"]), ("execution_failed", True))
        with self.assertRaisesRegex(r.InputError, "headless"):
            self.run_(FakeProjects(), self.task(task_id="board"), backend=hd.LOCAL_BACKEND)

    def _local_without_pid(self):
        proc = self.enterContext(patch.object(runners, "subprocess"))
        proc.Popen.return_value = SimpleNamespace(pid=12345)
        probe = self.enterContext(patch.object(runners, "os"))
        probe.waitpid.side_effect = ChildProcessError
        probe.killpg.side_effect = ProcessLookupError
        return self.run_(FakeProjects(), self.task(execution="headless"), backend=hd.LOCAL_BACKEND, wait_ms=0)

    def test_local_missing_pid_waits_for_late_exit_and_validates_result(self):
        out = self._local_without_pid()
        rc = self.receipt(out)
        self.assertEqual(out["status"], "delivery_uncertain")
        self.assertEqual(coordination.inspect()["active"], 1)
        rd = Path(rc["run_dir"])

        def publish(seconds):
            clock.elapsed += seconds
            write_result()(SimpleNamespace(worktree_of=lambda _: rc["worktree"]), (rd / "input.txt").read_text())
            (rd / "exit_code").write_text("0")

        clock = ObserverClock(rc["deadline_at"], 5)
        with patch.object(hd, "time", clock), patch.object(clock, "sleep", side_effect=publish):
            out = hd.collect_run(self.cwd, rc["run_id"], 3000)
        self.assertEqual((clock.elapsed, out["status"], out["task_outcome"]), (1, "completed", "success"))
        self.assertEqual(coordination.inspect()["active"], 0)
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["last_observation"], out["last_observation"])

    def test_local_missing_pid_keeps_slot_through_wait_budget_and_unconfirmed_stop(self):
        out = self._local_without_pid()
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"])["status"], "delivery_uncertain")
        clock = ObserverClock(out["deadline_at"], 3)
        with patch.object(hd, "time", clock):
            res = hd.collect_run(self.cwd, out["run_id"], 2500)
        self.assertEqual((clock.elapsed, res["status"], res["reassignment"]), (2.5, "delivery_uncertain", "collect_first"))
        self.assertFalse(self.receipt(res).get("process_exited"))
        self.assertEqual(coordination.inspect()["active"], 1)
        coordination.resolve(res["coordination_key"], "worker stopped and effects inspected")
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0)["status"], "execution_failed")
        self.assertEqual(coordination.inspect()["active"], 0)
        next_run = self.run_(FakeProjects(), self.task(task_id="next", execution="headless"),
                             backend=hd.LOCAL_BACKEND, wait_ms=0)
        self.assertIsNotNone(next_run["run_id"])

    def test_local_legacy_pid_failure_rechecks_only_without_a_stop(self):
        rc = self.receipt(self._local_without_pid())
        rd = Path(rc["run_dir"])
        rc.update(status="execution_failed", process_exited=True)
        old_note = "local CLI ended without an exit code (killed or stopped)"
        hd._observe(rc, note=old_note)
        hd.save(rc)
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["status"], "execution_failed")
        (rd / "exit_code").write_text("0")
        write_result(sha="bad")(SimpleNamespace(worktree_of=lambda _: rc["worktree"]), (rd / "input.txt").read_text())
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["status"], "result_invalid")
        write_result()(SimpleNamespace(worktree_of=lambda _: rc["worktree"]), (rd / "input.txt").read_text())
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["status"], "result_invalid")
        hd.save(rc)
        recovered = hd.collect_run(self.cwd, rc["run_id"], 0)
        self.assertEqual((recovered["status"], recovered["task_outcome"]), ("completed", "success"))
        hd._observe(rc, note="local CLI stopped without an exit code")
        hd.save(rc)
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["status"], "execution_failed")
        hd._observe(rc, note=old_note)
        hd.save(rc)
        hd._log_event(rc, {"state": "stop_sent"})
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["status"], "execution_failed")

    def test_local_observer_collects_exit_in_last_poll_gap(self):
        rc = self.receipt(self._local_without_pid())
        runners.os.killpg.side_effect = None  # the CLI is still running at every in-loop poll
        rd, remaining, notified = Path(rc["run_dir"]), 7, []
        clock = ObserverClock(rc["deadline_at"], remaining)

        def sleep(seconds):
            clock.elapsed += seconds
            if clock.elapsed >= remaining:  # exit evidence lands after the last poll, before the deadline
                write_result()(SimpleNamespace(worktree_of=lambda _: rc["worktree"]), (rd / "input.txt").read_text())
                (rd / "exit_code").write_text("0")

        with patch.object(hd, "time", clock), patch.object(hd, "_now", clock.now), \
             patch.object(lifecycle, "time", clock), patch.object(clock, "sleep", side_effect=sleep), \
             patch.object(hd, "_notify_settled", side_effect=lambda x: notified.append(x["status"])):
            lifecycle.watch(self.cwd, rc["run_id"])
        self.assertEqual((clock.elapsed, hd.load_receipt(self.cwd, rc["run_id"])["status"], notified[-1]),
                         (remaining, "completed", "completed"))
        self.assertEqual(coordination.inspect()["active"], 0)

    def test_local_waitpid_confirms_forced_exit(self):
        self.enterContext(patch.object(hd, "time", time))
        with patch.object(hd, "headless_argv", return_value=["sh", "-c", "exec sleep 30"]):
            out = self.run_(FakeProjects(), self.task(execution="headless"), backend=hd.LOCAL_BACKEND, wait_ms=0)
        os.killpg(self.receipt(out)["pid"], signal.SIGKILL)
        result = hd.collect_run(self.cwd, out["run_id"], 3000)
        self.assertEqual((result["status"], self.receipt(result)["exit_signal"]), ("execution_failed", signal.SIGKILL))
        self.assertEqual(coordination.inspect()["active"], 0)

    def test_notify_codex_binds_before_observer_and_delivers_persisted_fast_result(self):
        from bench_router import codex_notify
        caller = "11111111-1111-4111-8111-111111111111"
        task = self.task(execution="headless")
        self.enterContext(patch.object(codex_notify, "caller_binding", return_value=caller))
        self.enterContext(patch.object(runners, "subprocess")).Popen.return_value.pid = 12345

        def finish(rc):
            saved = hd.load_receipt(self.cwd, rc["run_id"])
            self.assertEqual((saved["pid"], saved["codex_notify_thread"], saved["codex_notify_home"]),
                             (12345, caller, codex_notify.daemon_home()))
            rd = Path(rc["run_dir"])
            write_result(status="partial")(SimpleNamespace(worktree_of=lambda _: rc["worktree"]), (rd / "input.txt").read_text())
            (rd / "exit_code").write_text("0")
            return True

        def delivered(rc):
            with hd.dispatch_lock(self.cwd):  # Dispatch and collect deliver outside the workspace lock.
                saved = hd.load_receipt(self.cwd, rc["run_id"])
                self.assertEqual((saved["status"], saved["task_outcome"]), ("completed", "partial"))
                self.assertTrue(Path(saved["result_path"]).is_file())

        observer = self.enterContext(patch.object(codex_notify, "spawn_local_observer", side_effect=finish))
        notify = self.enterContext(patch.object(codex_notify, "notify_final", side_effect=delivered))
        out = self.run_(FakeProjects(), task, backend=hd.LOCAL_BACKEND, wait_ms=0, notify_codex=True)
        self.assertEqual(out["status"], "completed")
        notify.assert_called_once()
        self.assertTrue(self.run_(FakeProjects(), task, backend=hd.LOCAL_BACKEND, notify_codex=True)["reused_receipt"])
        observer.assert_called_once()
        with patch.object(codex_notify, "caller_binding", return_value="22222222-2222-4222-8222-222222222222"):
            conflict = self.run_(FakeProjects(), task, backend=hd.LOCAL_BACKEND, notify_codex=True)
        self.assertEqual(conflict["status"], "conflict")
        self.assertEqual(self.receipt(out)["codex_notify_thread"], caller)

    def test_notify_codex_requires_new_or_matching_local_binding(self):
        from bench_router import cli, codex_notify
        task = self.task(execution="headless")
        with self.assertRaisesRegex(r.InputError, "live local"):
            cli._load(SimpleNamespace(notify_codex=True, dry_run=True))
        with self.assertRaisesRegex(r.InputError, "single local"):
            self.run_(FakeProjects(), task, backend=hd.EXTERNAL_BACKEND, notify_codex=True)
        out = self._local_without_pid()
        with patch.object(codex_notify, "caller_binding", return_value="11111111-1111-4111-8111-111111111111"):
            conflict = self.run_(FakeProjects(), task, backend=hd.LOCAL_BACKEND, notify_codex=True)
        self.assertEqual(conflict["status"], "conflict")
        self.assertNotIn("codex_notify_thread", self.receipt(out))

    def test_v113b_herdr_tui_runner_runs_in_its_own_workspace(self):
        self.enterContext(patch.object(hd, "time", time))  # a real process needs real waiting
        writer = (f"import os, sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); from test_p2 import write_result; "
                  "from types import SimpleNamespace; write_result()(SimpleNamespace(worktree_of=lambda _: os.getcwd()), sys.argv[1])")
        for i, (argv, status, code) in enumerate((([sys.executable, "-c", writer], "completed", "0"),
                                                  (["sh", "-c", "echo boom; exit 3", "x"], "execution_failed", "3"))):
            fake = FakeTui()
            with patch.object(hd, "headless_argv", return_value=argv):
                out = self.run_(fake, self.task(task_id=f"t{i}", execution="headless"), backend=hd.TUI_BACKEND)
            rc = self.receipt(out)
            self.assertEqual((out["status"], rc["exit_code"], out["backend"]), (status, code, hd.TUI_BACKEND), out["last_observation"])
            self.assertEqual((fake.ws_closed, rc["release"]["workspace_id"]), ([rc["workspace_id"]], rc["workspace_id"]))
            self.assertEqual(fake.runs[0][fake.runs[0].index("--cwd") + 1], rc["worktree"])  # the run's own worktree
            wait, = [w for w in fake.waits if w[1:3] == ["pane", "wait-output"]][:1]  # herdr waited, no 1 s polling
            self.assertEqual(wait[wait.index("--regex") + 1], f"^bench-router-exited-{rc['run_id']}$")
            self.assertNotRegex(fake.typed[0], f"bench-router-exited-{rc['run_id']}")  # the typed line never matches
        self.assertIn("boom", (Path(rc["run_dir"]) / "output.log").read_text("utf-8"))  # output survives the close
        fake = FakeTui()  # sh -c: the router appends the prompt, and a bare `sleep 30 PROMPT` exits at once
        with patch.object(hd, "headless_argv", return_value=["sh", "-c", "exec sleep 30"]):
            out = self.run_(fake, self.task(task_id="slow", execution="headless"), backend=hd.TUI_BACKEND, wait_ms=0)
        self.assertEqual(out["status"], "timed_out")
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "timed_out")  # pane still there
        self.assertIn("</dev/null 2>&1 | tee", fake.typed[0])  # stdin as in local, output kept
        self.assertNotIn("&& mv", fake.typed[0])  # exit_code is published only after tee has ended:
        self.assertRegex(fake.typed[0], r"\| tee \S+output\.log; mv \S+exit_code\.tmp \S+exit_code; printf ")
        home, fake.socket = fake.socket, "/home/u/.config/herdr/sessions/other/herdr.sock"  # another herdr session
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "delivery_uncertain")
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"], runner=fake)["status"], "delivery_uncertain")
        self.assertEqual(fake.ws_closed, [])  # ids there name someone else's workspaces: nothing closed
        fake.socket = home
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "timed_out")
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"], runner=fake)["status"], "stop_sent")
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((res["status"], self.receipt(res)["process_exited"]), ("execution_failed", True))
        from bench_router import runners
        self.assertEqual(runners.stop({"backend": hd.TUI_BACKEND})["code"], "stop_error")  # dispatch not done yet
        fake = FakeTui()
        fake.close_fail = 1  # the close after settling fails once
        with patch.object(hd, "headless_argv", return_value=[sys.executable, "-c", writer]):
            out = self.run_(fake, self.task(task_id="retry", execution="headless"), backend=hd.TUI_BACKEND)
        self.assertEqual((out["status"], fake.ws_closed, "error" in self.receipt(out)["release"]), ("completed", [], True))
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")
        rc = self.receipt(out)
        self.assertEqual((fake.ws_closed, "error" in rc["release"]), ([rc["workspace_id"]], False))  # retried, closed
        hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual(fake.ws_closed, [rc["workspace_id"]])  # nothing left to retry
        fake = FakeTui()
        with patch.object(hd, "headless_argv", return_value=["sh", "-c", "exec sleep 30"]):
            out = self.run_(fake, self.task(task_id="gone", execution="headless"), backend=hd.TUI_BACKEND, wait_ms=0)
        rc = self.receipt(out)
        fake.ws_closed.append(rc["workspace_id"])  # closed (stop or a human) just as the CLI wrote its exit code
        (Path(rc["run_dir"]) / "exit_code").write_text("0\n", "utf-8")
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertNotIn("error", self.receipt(res)["release"])  # already closed counts as released, no retries
        for proc in fake.procs.values():
            os.killpg(proc.pid, 9)
            proc.wait()
        fake = FakeTui()  # herdr restarts while the CLI runs: same pane id, new shell, nothing running
        with patch.object(hd, "headless_argv", return_value=["sh", "-c", "exec sleep 30"]):
            out = self.run_(fake, self.task(task_id="restart", execution="headless"), backend=hd.TUI_BACKEND, wait_ms=0)
        rc = self.receipt(out)
        self.assertEqual(rc["herdr_terminal"], "term_1")
        fake.restart()
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((res["status"], fake.ws_closed), ("execution_failed", [rc["workspace_id"]]))  # not "running" forever
        self.assertIn("replaced", res["last_observation"]["note"])
        fake = FakeTui()
        fake.version = "0.9.1"  # before 0.9.2 there is no completion_seq: refused before anything starts
        with patch.object(hd, "headless_argv", return_value=["true"]):
            out = self.run_(fake, self.task(task_id="old", execution="headless"), backend=hd.TUI_BACKEND)
        self.assertEqual((out["status"], fake.runs), ("execution_failed", []))
        self.assertIn("herdr update", out["last_observation"]["note"])
        fake.version = "0.9.2"  # the oldest accepted server
        with patch.object(hd, "headless_argv", return_value=["true"]):
            self.run_(fake, self.task(task_id="oldest", execution="headless"), backend=hd.TUI_BACKEND)
        self.assertEqual(len(fake.runs), 1)  # its workspace was created
        fake = FakeTui(run_error="herdr: server not running")
        with patch.object(hd, "headless_argv", return_value=["true"]):
            out = self.run_(fake, self.task(task_id="lost", execution="headless"), backend=hd.TUI_BACKEND)
        self.assertEqual(out["status"], "delivery_uncertain")
        again = self.run_(fake, self.task(task_id="lost", execution="headless"), backend=hd.TUI_BACKEND)
        self.assertEqual((again["reused_receipt"], len(fake.runs)), (True, 1))  # never typed a second time
        with self.assertRaisesRegex(r.InputError, "headless"):
            self.run_(FakeTui(), self.task(task_id="board"), backend=hd.LOCAL_BACKEND)
        self.assertEqual(hd.resolve_runner("herdr-tui", lambda _: None), hd.TUI_BACKEND)

    def test_v113c_herdr_tui_interactive_runs_a_live_agent(self):
        fake = FakeTui()
        out = self.run_(fake, self.task(task_id="chat"), backend=hd.TUI_BACKEND, wait_ms=0)
        rc = self.receipt(out)
        self.assertEqual(out["status"], "timed_out")  # the turn was seen working; not finished
        self.assertEqual(fake.last_prompt_cmd[5:], ["--wait", "--until", "working", "--until", "blocked", "--timeout", "20000"])
        start = next(iter(fake.agents.values()))
        self.assertEqual((start[start.index("--kind") + 1], start[start.index("--pane") + 1], start[start.index("--") + 1:]),
                         ("claude", rc["pane_id"], ["--model", "m", "--effort", "high"]))
        (name, prompt), = fake.agent_prompts
        self.assertEqual(name, rc["agent_name"])
        self.assertIn("do the thing", prompt)
        self.assertIn("end your turn", prompt)
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "also this", runner=fake)["status"], "sent")
        self.assertEqual(fake.agent_prompts[-1], (name, "also this"))
        self.assertIn("--wait", fake.last_prompt_cmd)  # tell, too, returns only once herdr saw the turn
        fake.agent_status = "blocked"  # a permission question: surfaced, nothing closed
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((res["status"], self.receipt(res)["diagnostic_tail"], fake.ws_closed),
                         ("blocked", fake.screen, []))
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "x", runner=fake)["status"], "delivery_uncertain")
        fake.agent_status = "working"  # answered in the pane
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "timed_out")
        fake.socket = "/other/herdr.sock"
        with self.assertRaisesRegex(r.InputError, "another herdr server"):
            hd.tell_run(self.cwd, out["run_id"], "x", runner=fake)
        fake.socket = "/home/u/.config/herdr/herdr.sock"
        fake.agent_status = "idle"  # idle but herdr marks no finished turn: not settled
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "timed_out")
        fake.finish()  # turn ended without results: invalid, workspace stays for inspection
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "result_invalid")
        self.assertEqual(fake.ws_closed, [])
        # a second run, finished with valid results: completed, its own workspace closed
        fake = FakeTui()  # the receipt already says "attempted" while the prompt is in flight (a crash there must not resend)
        seen = []
        fake.on_agent_prompt = lambda: seen.append(next(x for x in hd.receipts(self.cwd) if x["task_id"] == "chat2")["delivery_state"])
        out = self.run_(fake, self.task(task_id="chat2"), backend=hd.TUI_BACKEND, wait_ms=0)
        self.assertEqual(seen, ["submission_attempted"])
        rc = self.receipt(out)
        write_result()(SimpleNamespace(worktree_of=lambda _: rc["worktree"]), fake.agent_prompts[0][1])
        fake.finish("idle")  # the first turn wrote valid results, but nobody collected yet
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "one more change", runner=fake)["status"], "sent")
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((res["status"], fake.ws_closed), ("timed_out", []))  # the told turn runs on, not cut off
        fake.finish()
        res = hd.collect_run(self.cwd, out["run_id"], 60000, runner=fake)
        self.assertEqual((res["status"], fake.ws_closed), ("completed", [rc["workspace_id"]]))
        wait = fake.waits[-1]  # the waiting collect asked herdr to block, instead of polling agent get each second
        self.assertEqual((wait[1:3], wait[wait.index("--until") + 1]), (["agent", "wait"], "idle"))
        self.assertIn("--timeout", wait)
        with self.assertRaisesRegex(r.InputError, "settled"):
            hd.tell_run(self.cwd, out["run_id"], "late", runner=fake)
        # the agent cannot start (folder trust question): nothing sent, workspace closed, round stays free
        fake = FakeTui()
        fake.start_error = '{"error":{"code":"agent_not_ready"}}'
        out = self.run_(fake, self.task(task_id="trust"), backend=hd.TUI_BACKEND, wait_ms=0)
        self.assertEqual((out["status"], fake.prompt_calls, len(fake.ws_closed)), ("execution_failed", 0, 1))
        self.assertIn("nothing sent", out["last_observation"]["note"])
        self.assertIn("trust", out["last_observation"]["note"])
        # herdr restarts mid-turn and resumes the conversation in a new terminal: failed, not "working" forever
        fake = FakeTui()
        out = self.run_(fake, self.task(task_id="restart2"), backend=hd.TUI_BACKEND, wait_ms=0)
        fake.restart()
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((res["status"], len(fake.ws_closed)), ("execution_failed", 1))
        # the agent vanished (workspace closed by a human)
        fake = FakeTui()
        out = self.run_(fake, self.task(task_id="gone2"), backend=hd.TUI_BACKEND, wait_ms=0)
        fake.agents.clear()
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "execution_failed")
        # interactive tasks need a profile herdr can express and a prompt that fits one argument
        self.cfg = config([profile("a", kind="claude", executable="claude", args=["--add-dir", "/x"])])
        out = self.run_(FakeTui(), self.task(task_id="args"), backend=hd.TUI_BACKEND, wait_ms=0)
        self.assertEqual(out["status"], "execution_failed")
        self.cfg = config([profile("a", kind="claude", executable="claude", args=["--model", "m", "--effort", "high"])])
        # last: an unresolved run holds the repository, so nothing can follow it
        # a lost prompt response is never resubmitted
        fake = FakeTui()
        fake.prompt_error = "herdr: timeout"
        out = self.run_(fake, self.task(task_id="lost2"), backend=hd.TUI_BACKEND, wait_ms=0)
        self.assertEqual(out["status"], "delivery_uncertain")
        self.run_(fake, self.task(task_id="lost2"), backend=hd.TUI_BACKEND, wait_ms=0)
        self.assertEqual(fake.prompt_calls, 1)
        res = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)  # idle, but no turn ever finished
        self.assertEqual(res["status"], "timed_out")  # left for a human to inspect, never settled as invalid

    def test_v114_auto_runner_follows_herdr_projects_on_path(self):
        self.assertEqual(hd.resolve_runner("auto", which), hd.BACKEND)
        self.assertEqual(hd.resolve_runner("auto", lambda _: None), hd.LOCAL_BACKEND)
        self.assertEqual(hd.resolve_runner("auto", lambda _: None, execution="interactive"), hd.ACP_BACKEND)
        self.assertEqual(hd.resolve_runner("auto", which, execution="interactive"), hd.BACKEND)
        self.assertEqual(hd.resolve_runner("external", lambda _: None), hd.EXTERNAL_BACKEND)
        with patch.dict(os.environ, {"BENCH_ROUTER_RUNNER": "local"}):
            self.assertEqual(hd.resolve_runner(None, which), hd.LOCAL_BACKEND)
        with self.assertRaises(r.InputError):
            hd.resolve_runner("cloud", which)

    def test_validated_results_handoff_once_without_merging_or_cleanup(self):
        from bench_router.lifecycle import finalize
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake)
        rc = self.receipt(out)
        self.assertEqual(rc["ready"]["state"], "ready")
        self.assertTrue(Path(out["worktree"]).exists())
        self.assertTrue(Path(out["result_path"]).exists())
        self.assertTrue(finalize(rc, fake))
        self.assertEqual(sum(c[0] == "ready" for c in fake.calls), 1)
        self.assertFalse(any(c[0] in ("accept", "merge", "done") for c in fake.calls))
        self.assertFalse(any(c[0] == "hc" and c[1] == "rm" for c in fake.calls))
        self.assertFalse(subprocess.run(["git", "-C", self.cwd, "branch", "--list", "br-base/*"],
                                        check=True, capture_output=True, text=True).stdout.strip())

    def test_ready_can_remove_worktree_after_result_copy(self):
        fake = FakeProjects(on_prompt=write_result())
        def cleanup_on_ready(cmd, **kw):
            if cmd[1] == "ready":
                task = fake.tasks[cmd[2]]
                subprocess.run(["git", "-C", task["folder"], "worktree", "remove", "--force", task["worktree"]],
                               check=True, capture_output=True)
            return fake(cmd, **kw)
        out = self.run_(cleanup_on_ready)
        self.assertEqual(out["status"], "completed")
        self.assertFalse(Path(out["worktree"]).exists())
        self.assertIsNone(hd.check_result(self.receipt(out))[1])

    def test_ready_skips_partial_and_legacy_runs(self):
        from bench_router.lifecycle import finalize
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake)
        rc = self.receipt(out)
        fake.calls.clear()
        for extra in ({"task_outcome": "partial"}, {"base_branch": "br-base/old"}):
            self.assertFalse(finalize({**rc, "ready": None, **extra}, fake))
        self.assertFalse(fake.calls)

    def test_ready_response_loss_does_not_repeat_submission(self):
        from bench_router.lifecycle import finalize
        fake = FakeProjects(on_prompt=write_result())
        def lost(cmd, **kw):
            if cmd[1] == "ready":
                raise subprocess.TimeoutExpired(cmd, 15)
            return fake(cmd, **kw)
        out = self.run_(lost)
        rc = self.receipt(out)
        self.assertEqual(rc["ready"]["state"], "uncertain")
        self.assertFalse(finalize(rc, fake))
        self.assertFalse(any(c[0] == "ready" for c in fake.calls))

    def test_worker_settings(self):
        p = lambda kind, args: {"kind": kind, "args": args}
        self.assertEqual(hd.worker_settings(p("claude", [])), ["--agent", "claude", "--model", "default"])
        self.assertEqual(hd.worker_settings(p("codex", ["-m", "x", "-c", 'model_reasoning_effort="high"'])),
                         ["--agent", "codex", "--model", "x", "--effort", "high"])
        for bad in (["--add-dir", "/x"], ["-m"], ["-c", "sandbox=x"]):
            self.assertIsNone(hd.worker_settings(p("codex", bad)), bad)

    def test_agy_interactive_keeps_profile_flags_through_start_and_resume(self):
        for i, args in enumerate((["--model", "gemini-4-argon", "--effort", "high"],
                                  ["--model", "gemini-4-argon-high"], [])):
            with self.subTest(args=args):
                self.cfg = config([profile("a", kind="agy", executable="agy", args=args)])
                fake = FakeProjects(on_prompt=write_result())
                out = self.run_(fake, self.task(task_id=f"agy-{i}"))
                self.assertEqual(out["status"], "completed")
                task = fake.tasks[out["thread_id"]]
                expected = ["agy", *args, "--prompt-interactive"]
                self.assertEqual(task["argv"], expected)
                self.assertNotIn("--dangerously-skip-permissions", task["argv"])
                hd.resume_run(self.cwd, out["run_id"], runner=fake)
                self.assertEqual(task["resumed_argv"], expected)

    def test_codex_interactive_runs_without_sandbox_through_start_and_resume(self):
        p = profile("a")
        args = p["args"]
        self.cfg = config([p])
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake, self.task(task_id="codex-sbx"))
        self.assertEqual(out["status"], "completed")
        task = fake.tasks[out["thread_id"]]
        expected = ["codex", *args, "--dangerously-bypass-approvals-and-sandbox"]
        self.assertEqual(task["argv"], expected)
        hd.resume_run(self.cwd, out["run_id"], runner=fake)
        self.assertEqual(task["resumed_argv"], expected)

    def test_shepherdr_split_start_recovers_without_starting_twice(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.start_error = True
        out = self.run_(fake)
        self.assertEqual((out["status"], out["thread_id"]), ("delivery_uncertain", "repo#1"))
        fake.start_error = False
        self.assertEqual(self.run_(fake)["status"], "completed")
        self.assertEqual((len(fake.adds), len(fake.prompts)), (1, 1))

    def test_shepherdr_worktrees_off_never_starts_in_user_checkout(self):
        fake = FakeProjects()
        fake.mode = "here"
        out = self.run_(fake)
        self.assertEqual((out["status"], fake.prompts), ("execution_failed", []))
        self.assertEqual(len(fake.adds), 1)
        from bench_router import coordination
        self.assertEqual(coordination.inspect()["active"], 0)

    def test_target_branch_failure_settles_before_submission(self):
        from bench_router import parallel, coordination
        original = parallel._git
        def git(cwd, *args, **kwargs):
            if args[0] == "branch":
                raise r.InputError("cannot lock ref")
            return original(cwd, *args, **kwargs)
        fake = FakeProjects()
        with patch.object(parallel, "_git", side_effect=git):
            out = self.run_(fake)
        self.assertEqual((out["status"], out["delivery_state"], fake.adds),
                         ("execution_failed", "not_attempted", []))
        self.assertEqual(coordination.inspect()["active"], 0)

    def test_shepherdr_finished_turn_hands_off_after_collection(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.updates = {"state": "running", "status": "working", "needs": None}
        out = self.run_(fake)
        self.assertEqual(out["status"], "completed")
        self.assertIn("do not call herdr-task ready", fake.prompts[0])
        self.assertTrue(any(c[0] == "ready" for c in fake.calls))
        self.assertFalse(any(c[0] in ("accept", "done") for c in fake.calls))

    def test_legacy_receipt_never_controls_new_core(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake, wait_ms=0)
        rc = self.receipt(out)
        rc["backend"] = "projects-1.2"
        hd.save(rc)
        fake.calls.clear()
        for operation in (lambda: hd.collect(rc, 0, runner=fake),
                          lambda: hd.stop_run(self.cwd, out["run_id"], runner=fake),
                          lambda: hd.resume_run(self.cwd, out["run_id"], runner=fake),
                          lambda: hd.tell_run(self.cwd, out["run_id"], "hello", runner=fake)):
            with self.assertRaises(r.InputError):
                operation()
        self.assertEqual(fake.calls, [])

    def test_auto_requires_core_and_task_cli(self):
        for missing in (hd.HERDR_BIN, hd.PROJECTS_BIN):
            self.assertEqual(hd.resolve_runner("auto", lambda name: None if name == missing else "/bin/tool"),
                             hd.LOCAL_BACKEND)

    def test_stop_cancels_queued_task_without_starting_it_again(self):
        fake = FakeProjects(after_status="working")
        fake.pending = fake.queue_only = True
        out = self.run_(fake, wait_ms=0)
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"], runner=fake)["status"], "stop_sent")
        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual(got["status"], "execution_failed")
        self.assertTrue(self.receipt(got)["process_exited"])
        self.assertEqual(len(fake.prompts), 0)

    def test_stop_cancels_queued_headless_card(self):
        fake = FakeProjects(after_status="working")
        fake.pending = fake.queue_only = True
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"], runner=fake)["status"], "stop_sent")
        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual(got["status"], "execution_failed")
        self.assertTrue(self.receipt(got)["process_exited"])

    def test_per_repository_space_is_recorded_and_replayed(self):
        path = Path(self.cwd) / ".bench-router" / "shepherdr.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text('{"space":"sp-repository"}', "utf-8")
        fake = FakeProjects(on_prompt=write_result())
        with patch.dict(os.environ, {"BENCH_ROUTER_HERDR_SESSION":"", "BENCH_ROUTER_SPACE":""}):
            out = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], runner=fake, which=which, profile_id="a")
            self.assertEqual(self.receipt(out)["herdr_session"], "sp-repository")
            path.unlink()
            again = hd.dispatch(self.task(), self.cfg, MAPPING, None, [], runner=fake, which=which, profile_id="a")
            self.assertEqual((again["status"], len(fake.prompts)), ("completed", 1))

    def test_v22_not_started_cannot_complete(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.pending = True
        out = self.run_(fake)
        self.assertEqual((out["status"], out["delivery_state"]), ("timed_out", "submission_attempted"))
        self.assertIsNone(out["result_path"])
        fake.pending = False
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v23_completed_with_contract(self):
        out = self.run_(FakeProjects(on_prompt=write_result(status="partial")))
        self.assertEqual((out["status"], out["task_outcome"], out["delivery_state"]),
                         ("completed", "partial", "activity_observed"))
        self.assertTrue(os.path.isabs(out["result_path"]) and Path(out["manifest_path"]).is_file())
        self.assertTrue(out["selected"]["profile_fingerprint"])

    def test_v24_settled_but_invalid_result(self):
        cases = {"missing": None, "old_run": write_result(run_id="00000000-0000-0000-0000-000000000000"),
                 "nonce": write_result(nonce="f" * 32), "hash": write_result(sha="0" * 64)}
        for i, (name, act) in enumerate(cases.items()):
            with self.subTest(name):
                out = self.run_(FakeProjects(on_prompt=act), self.task(task_id=f"t{i}"))
                self.assertEqual(out["status"], "result_invalid")
                self.assertIsNone(out["result_path"])

    def test_v25_path_and_size_attacks(self):
        def huge(fake, prompt):
            write_result()(fake, prompt)
            (result_dir(fake, prompt) / "result.json").write_bytes(b" " * (hd.RESULT_JSON_MAX + 1))
        for i, act in enumerate((huge, write_result(body="  \n"))):
            self.assertEqual(self.run_(FakeProjects(on_prompt=act), self.task(task_id=f"p{i}"))["status"], "result_invalid")
        outside = Path(self.cwd) / "secret.md"
        outside.write_text("secret", "utf-8")
        def symlinked(fake, prompt):
            write_result()(fake, prompt)
            rd = result_dir(fake, prompt)
            (rd / "result.md").unlink()
            (rd / "result.md").symlink_to(outside)
        if os.name == "nt":
            original = Path.is_symlink
            with patch.object(Path, "is_symlink", lambda p: p.name == "result.md" or original(p)):
                out = self.run_(FakeProjects(on_prompt=write_result()), self.task(task_id="link"))
        else:
            out = self.run_(FakeProjects(on_prompt=symlinked), self.task(task_id="link"))
        self.assertEqual(out["status"], "result_invalid")

    def test_v26_timeout_no_resend_then_collect(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        self.assertEqual(out["status"], "timed_out")
        self.assertTrue(all(0 < kw["timeout"] <= 5 for cmd, kw in fake.kwargs if cmd not in ("--version", "--help")))
        again = self.run_(fake)
        self.assertEqual((len(fake.prompts), again["reused_receipt"], again["run_id"]), (1, True, out["run_id"]))
        write_result()(fake, fake.prompts[0])
        fake.status = "idle"
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v27_crash_after_submission_attempted(self):
        class Crash(Exception):
            pass

        fake = FakeProjects()

        def crash(f, prompt):
            raise Crash()
        fake.on_prompt = crash
        with self.assertRaises(Crash):
            self.run_(fake)
        rc = hd.receipts(self.cwd)[0]
        self.assertEqual((rc["status"], rc["delivery_state"]), ("dispatching", "submission_attempted"))
        fake.on_prompt, fake.status = None, "idle"
        out = self.run_(fake)  # 재실행: 재전송 없이 collect
        self.assertEqual((len(fake.prompts), out["status"], out["reused_receipt"]), (1, "delivery_uncertain", True))

    def test_v28_conflicts_and_locks(self):
        fake = FakeProjects(on_prompt=write_result())
        first = self.run_(fake)
        self.assertEqual(self.run_(fake)["status"], "completed")  # 같은 hash: 기록 재사용
        self.assertEqual(len(fake.prompts), 1)
        self.assertEqual(self.run_(fake, self.task(prompt="different"))["status"], "conflict")
        with hd.dispatch_lock(self.cwd):
            self.assertEqual(self.run_(fake, self.task(task_id="t2"))["status"], "conflict")
            child = subprocess.run([sys.executable, "-c",
                                    "import sys\nfrom bench_router import herdr as h\n"
                                    "try:\n with h.dispatch_lock(sys.argv[1]): print('acquired')\n"
                                    "except h.Busy: print('busy')",
                                    self.cwd], capture_output=True, text=True, check=True)
            self.assertEqual(child.stdout.strip(), "busy")
        stuck = FakeProjects(after_status="working")
        self.run_(stuck, self.task(task_id="t3"))
        blocked = self.run_(fake, self.task(task_id="t4"))
        self.assertEqual(blocked["status"], "conflict")
        self.assertEqual(blocked["warnings"][-1]["code"], "coordination")
        self.assertEqual(first["status"], "completed")

    def test_dispatch_lock_waits_out_a_brief_holder(self):
        import threading
        held = threading.Event()
        def observer():
            with hd.dispatch_lock(self.cwd):
                held.set()
                REAL_SLEEP(0.3)
        th = threading.Thread(target=observer)
        th.start()
        held.wait()
        with hd.dispatch_lock(self.cwd):  # a brief observer poll is not a conflict
            pass
        th.join()

    def test_v29_agent_gone_or_partial(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        write_result()(fake, fake.prompts[0])
        fake.gone = True  # Agent 종료: 파일만으로 성공 선언 금지
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "execution_failed")
        fb = hd.feedback(self.cwd, out["run_id"], "fail", "orchestrator", "agent exited")
        self.assertEqual((fb["status"], fb["receipt_status"]), ("recorded", "execution_failed"))
        from bench_router import coordination
        coordination.resolve(out["coordination_key"], "worker gone; partial effects inspected")
        out = self.run_(FakeProjects(on_prompt=write_result(status="fail")), self.task(task_id="t9"))
        self.assertEqual((out["status"], out["task_outcome"]), ("completed", "fail"))  # 수신 성공 ≠ 작업 성공

    def test_blocked_after_prompt_returns_screen(self):
        out = self.run_(FakeProjects(after_status="blocked"))  # live smoke: mv 권한 승인 대기
        self.assertEqual((out["status"], out["delivery_state"]), ("blocked", "activity_observed"))
        self.assertIn("command not found", out["diagnostic_tail"])
        self.assertNotIn("원자적", hd.contract_text(hd.load_receipt(self.cwd, out["run_id"])))

    def test_v60_version_drift_blocks_submission(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.version = "2"
        with self.assertRaises(r.InputError):
            self.run_(fake)
        self.assertEqual((fake.prompts, hd.receipts(self.cwd)), ([], []))

    def test_newer_core_version_is_accepted(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.core_version = "hc 0.1.19"
        self.assertEqual(self.run_(fake)["status"], "completed")

    def test_core_session_is_recorded_and_used(self):
        path = Path(self.cwd) / ".bench-router" / "shepherdr.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text('{"core_session":"shepherdr"}', "utf-8")
        fake = FakeSessionProjects(board_session="shepherdr", on_prompt=write_result())
        out = self.run_(fake)
        self.assertEqual(self.receipt(out)["project_binding"]["session"], "shepherdr")
        # --version/--help probe the protocol before a session is chosen; they only drop inherited sockets.
        self.assertTrue(all(kw["env"]["HC_SESSION"] == "shepherdr" for op, kw in fake.kwargs
                            if "env" in kw and op not in ("--version", "--help")))

    def test_custom_32_session_uses_passive_core_identity_and_detects_replacement(self):
        fixtures = SPIKE / "session"
        core = Path(os.environ["XDG_STATE_HOME"]) / "herdr-core/custom/core.json"
        core.parent.mkdir(parents=True)
        core.write_bytes((fixtures / "core_json_after_shepherdr.out").read_bytes())
        fake = FakeSessionProjects(board_session="custom", after_status="working")
        with patch.dict(os.environ, {"SHEPHERDR_SESSION": "custom", "HC_SESSION": "default",
                                     "HC_SOCKET": "/foreign.sock"}):
            out = self.run_(fake, wait_ms=0)
            binding = self.receipt(out)["project_binding"]
            self.assertEqual((binding["session"], binding["core_id"]), ("custom", json.loads(core.read_text())["id"]))
            self.assertFalse(any(cmd[1] == "server" for _, cmd in fake.commands))
            with patch.dict(os.environ, {"SHEPHERDR_SESSION": "other"}):
                self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "timed_out")
            core.write_text('{"id":"replacement"}')
            fake.commands.clear()
            got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
            self.assertEqual((got["status"], fake.mutations()), ("delivery_uncertain", []))

    def test_start_rejects_terminal_missing_from_recorded_session(self):
        fake = FakeProjects(after_status="working")
        original_core = fake._core
        fake._core = lambda argv: fake._ok({"terminals": []}) if argv[0] == "ls" else original_core(argv)
        out = self.run_(fake)
        self.assertEqual(out["status"], "delivery_uncertain")
        self.assertEqual(fake.closed, [])

    def test_v119_collect_after_32_core_session_mismatch_keeps_run_uncertain(self):
        fake = FakeSessionProjects(board_session="shepherdr", hc_session="default", after_status="working")
        foreign = fake.add_unrelated_terminal("default")
        with patch.dict(os.environ, {"HC_SESSION": "shepherdr"}):
            out = self.run_(fake, wait_ms=0)
        key = out["thread_id"]
        self.assertEqual((out["status"], fake.sessions["shepherdr"][key]["address"]), ("delivery_uncertain", "t1"))
        write_result()(fake, fake.prompts[0])
        fake.status = "idle"
        fake.commands.clear()

        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        foreign_controls = [cmd for session, cmd in fake.mutations() if session == "default" and cmd[0] == hd.HERDR_BIN]
        self.assertIn("session", self.receipt(got)["last_observation"]["note"])
        self.assertEqual((got["status"], got["thread_id"], got["release"], foreign_controls,
                          fake.sessions["default"].get(foreign["task"])),
                         ("delivery_uncertain", key, None, [], foreign))

    def test_v120_31_missing_named_session_is_diagnosed_before_add(self):
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "misspelled"}):
            try:
                out = self.run_(fake, wait_ms=0)
            except r.InputError as exc:
                diagnosis = str(exc)
            else:
                observation = self.receipt(out)["last_observation"] if out.get("receipt_path") else None
                diagnosis = f"{observation} {out.get('warnings')}"

        self.assertEqual(fake.mutations(), [], diagnosis)
        self.assertRegex(diagnosis, r"(?i)session.*misspelled|misspelled.*session")

    def test_v121_31_start_rejection_records_unstarted_card_without_resubmission(self):
        fake = FakeSessionProjects(after_status="working")
        fake.add_unrelated_terminal("other")  # The named core is reachable before the board rejects start.
        fake.reject_start = True
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, wait_ms=0)
            before_replay = self.receipt(out)
            fake.commands.clear()
            replay = self.run_(fake, wait_ms=0)

        self.assertEqual((before_replay["thread_id"], replay["thread_id"], replay["run_id"]),
                         ("repo#1", "repo#1", out["run_id"]))
        self.assertEqual((fake.mutations(), len(fake.tasks), fake.prompts), ([], 1, []))
        observation = before_replay["last_observation"]
        self.assertRegex(f"{observation.get('agent_status')} {observation.get('note')}",
                         r"(?i)todo|not[ _-]started|nothing started|never started|start (?:was )?(?:refused|rejected)")

    def test_board_stopped_with_live_terminal_holds_headless_admission(self):
        fake = FakeSessionProjects(board_session="shepherdr", after_status="working")
        fake.on_run = headless_cli(exit_code=143, result=False)
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        fake.stopped.add(out["thread_id"])
        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        from bench_router import coordination
        self.assertEqual((got["status"], coordination.load(out["coordination_key"])["active"]), ("timed_out", True))
        self.assertFalse(self.receipt(got).get("process_exited"))

    def test_ready_handoff_near_the_deadline_keeps_its_full_timeout(self):
        # A lost Ready response is never repeated, so neither the observer's nor collect's deadline budget may cut it short.
        fake = FakeSessionProjects(board_session="shepherdr")
        fake.on_run = headless_cli(exit_code=0, result=True)
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        clock = ObserverClock(self.receipt(out)["deadline_at"], 1)
        handoffs = []

        def runner(cmd, **kw):
            if cmd[1:2] == ["ready"]:
                handoffs.append(kw["timeout"])
            return fake(cmd, **kw)

        self.watch_(out, runner, clock)
        self.assertEqual(handoffs, [hd.SHORT_CALL_S])

    def test_board_stopped_after_clean_exit_settles_while_terminal_is_live(self):
        # Shepherdr marks a finished headless card needs=stopped; a process the agent left behind can keep its terminal live.
        fake = FakeSessionProjects(board_session="shepherdr", after_status="working")
        fake.on_run = headless_cli(exit_code=0, result=True)
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        fake.stopped.add(out["thread_id"])
        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((got["status"], self.receipt(got).get("exit_code")), ("completed", "0"))

    def test_finished_fixture_ends_headless_run_and_allows_cleanup(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        pane = fake.panes[out["thread_id"]]
        ended = json.loads((SPIKE / "stop/get_t0.out").read_text())
        pane.update(ended, address=pane["address"], labels=pane["labels"], task=pane["task"])
        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertTrue(self.receipt(got)["process_exited"])
        self.assertEqual(got["status"], "execution_failed")
        rc = dict(self.receipt(got), execution="interactive")
        hd.release(rc, fake)
        self.assertEqual(fake.closed, [pane["address"]])

    def test_v122_not_found_in_bound_core_confirms_headless_terminal_gone(self):
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        del fake.panes[out["thread_id"]]
        fake.commands.clear()

        got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((got["status"], bool(self.receipt(got).get("process_exited")), fake.mutations()),
                         ("execution_failed", True, []))

    def test_v123_terminal_absence_board_stop_and_lookup_error_are_distinct(self):
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        del fake.panes[out["thread_id"]]
        fake.commands.clear()

        def observe():
            return self.receipt(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake))

        fake.pane_error = "synthetic core lookup timeout"
        transient = observe()
        fake.pane_error = None
        missing = observe()
        fake.stopped.add(out["thread_id"])
        confirmed = observe()

        def observation(rc):
            evidence = {key: value for key, value in rc["last_observation"].items() if key != "at"}
            return rc["status"], evidence

        self.assertEqual((missing["status"], confirmed["status"], observation(missing) == observation(transient),
                          fake.mutations()), ("execution_failed", "execution_failed", False, []))
        self.assertEqual(transient["status"], "delivery_uncertain")

    def test_v124_observer_retries_transient_lookup_and_ends_on_board_stop(self):
        fake = FakeSessionProjects(after_status="working")
        task = self.task(execution="headless", constraints={"timeout_ms": 20000})
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, task, wait_ms=0)
        remaining = 12
        clock = ObserverClock(self.receipt(out)["deadline_at"], remaining)
        board_queries = []
        failures = []
        fake.commands.clear()

        def runner(cmd, **kw):
            if cmd[:2] == [hd.PROJECTS_BIN, "show"]:
                board_queries.append(clock.elapsed)
            if cmd[:2] == [hd.HERDR_BIN, "get"] and not failures:
                failures.append(clock.elapsed)
                fake.pane_error = "synthetic core lookup timeout"
                try:
                    return fake(cmd, **kw)
                finally:
                    fake.pane_error = None
                    del fake.panes[out["thread_id"]]
                    fake.stopped.add(out["thread_id"])
            return fake(cmd, **kw)

        self.watch_(out, runner, clock)
        self.assertEqual((len(failures), self.receipt(out)["status"], fake.mutations()), (1, "execution_failed", []))
        self.assertGreaterEqual(len(board_queries), 2)
        self.assertTrue(all(query < remaining for query in board_queries), board_queries)
        self.assertLess(clock.elapsed, remaining)

    def test_v125_observer_never_requeries_transient_lookup_after_deadline(self):
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        remaining = 1
        clock = ObserverClock(self.receipt(out)["deadline_at"], remaining)
        queries = []
        fake.commands.clear()

        def runner(cmd, **kw):
            if cmd[:2] == [hd.PROJECTS_BIN, "show"] or cmd[:2] == [hd.HERDR_BIN, "get"]:
                queries.append((cmd[1], clock.elapsed))
            if cmd[:2] == [hd.HERDR_BIN, "get"]:
                # In the loop within the budget; the one final observation at the deadline gets the floor.
                self.assertLessEqual(kw["timeout"], remaining if clock.elapsed < remaining else hd.OBSERVE_FLOOR_S)
                clock.elapsed += remaining  # The transient lookup consumes the remaining budget.
                fake.pane_error = "synthetic core lookup timeout"
            return fake(cmd, **kw)

        self.watch_(out, runner, clock)
        self.assertIn(("get", 0), queries)
        late = [query for query in queries if query[1] >= remaining]
        self.assertEqual(([query for query in late if query[1] > remaining], fake.mutations()), ([], []))
        self.assertEqual([name for name, _ in late].count("get"), 1)  # a single final collect, then the observer ends

    def test_v126_unsupported_protocol_headless_collect_sends_no_mutations(self):
        fake = FakeSessionProjects()
        fake.on_run = headless_cli()
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        self.assertEqual(out["status"], "timed_out")
        self.assertTrue(Path(out["receipt_path"]).with_name("exit_code").exists())
        fake.version = "2"
        fake.commands.clear()

        try:
            hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        except r.InputError:
            pass

        ready_calls = [cmd for _, cmd in fake.commands if cmd[:2] == (hd.PROJECTS_BIN, "ready")]
        self.assertEqual((fake.mutations(), ready_calls), ([], []))

    def test_v127_unsupported_protocol_cleanup_retry_sends_no_mutations(self):
        fake = FakeSessionProjects(on_prompt=write_result())
        # Produce a completed receipt interrupted before either ready or terminal cleanup ran.
        with patch.dict(os.environ, {"HC_SESSION": "default"}), patch.object(hd, "release"):
            out = self.run_(fake)
        rc = self.receipt(out)
        self.assertEqual((rc["status"], rc.get("ready"), rc.get("release")), ("completed", None, None))
        fake.version = "2"
        fake.commands.clear()

        try:
            hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        except r.InputError:
            pass

        ready_calls = [cmd for _, cmd in fake.commands if cmd[:2] == (hd.PROJECTS_BIN, "ready")]
        self.assertEqual((fake.mutations(), ready_calls), ([], []))

    def test_v128_resumed_terminal_without_task_label_is_identity_mismatch(self):
        from bench_router import coordination
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, wait_ms=0)
            key = out["thread_id"]

            def runner(cmd, **kw):
                got = fake(cmd, **kw)
                if cmd[:2] == [hd.PROJECTS_BIN, "resume"]:  # the new terminal belongs to another card
                    fake.panes[key]["labels"] = {"herdr.task": "other#9"}
                return got

            with self.assertRaisesRegex(r.InputError, "identity mismatch"):
                hd.resume_run(self.cwd, out["run_id"], runner=runner)
            self.assertEqual(self.receipt(out)["identity"], "mismatch")
            fake.commands.clear()
            for control in (lambda: hd.tell_run(self.cwd, out["run_id"], "hi", runner=fake),
                            lambda: hd.stop_run(self.cwd, out["run_id"], runner=fake)):
                with self.assertRaisesRegex(r.InputError, "reconcile manually"):
                    control()
            got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((got["status"], fake.commands, fake.tells, fake.closed), ("delivery_uncertain", [], [], []))
        self.assertTrue(coordination.load(got["coordination_key"])["active"])

    def test_v129_partial_stop_records_each_terminal_and_holds_admission(self):
        from bench_router import coordination
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, wait_ms=0)
            key = out["thread_id"]
            fake.panes["second"] = {"address": "t2", "task": key, "labels": {"herdr.task": key}, "state": "live"}

            def runner(cmd, **kw):
                if cmd[:3] == [hd.HERDR_BIN, "kill", "t2"]:
                    return subprocess.CompletedProcess(cmd, 1, "", "synthetic kill failure")
                return fake(cmd, **kw)

            stop = hd.stop_run(self.cwd, out["run_id"], runner=runner)
            self.assertEqual(stop["status"], "delivery_uncertain")
            self.assertEqual(fake.closed, ["t1"])
            fake.panes["second"]["task"] = None  # the board no longer lists t2, but hc still has it live
            got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
            rc = self.receipt(got)
            self.assertEqual([(x["terminal_id"], bool(x["error"])) for x in rc["stop"]["terminals"]],
                             [("t1", False), ("t2", True)])
            self.assertEqual((got["status"], rc["process_exited"]), ("execution_failed", False))
            self.assertTrue(coordination.load(got["coordination_key"])["active"])
            del fake.panes["second"]  # exit evidence for the last terminal
            got = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertTrue(self.receipt(got)["process_exited"])
        self.assertFalse(coordination.load(got["coordination_key"])["active"])

    def test_v130_collect_and_stop_calls_are_bounded_by_the_run_deadline(self):
        fake = FakeSessionProjects(after_status="working")
        timeouts = []

        def runner(cmd, **kw):
            timeouts.append((cmd[0], cmd[1], kw["timeout"]))
            return fake(cmd, **kw)

        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, wait_ms=0)  # timeout_ms 5000: under 5 s remain
            hd.collect_run(self.cwd, out["run_id"], 0, runner=runner)
            hd.stop_run(self.cwd, out["run_id"], runner=runner)
        self.assertIn((hd.HERDR_BIN, "kill"), {call[:2] for call in timeouts})
        self.assertTrue(all(0 < t <= 5 for *_, t in timeouts), timeouts)

    def test_v131_inherited_foreign_sockets_never_reach_task_or_core_calls(self):
        fake = FakeSessionProjects(after_status="working")
        envs = []

        def runner(cmd, **kw):
            envs.append((cmd[:2], kw.get("env", os.environ)))
            return fake(cmd, **kw)

        with patch.dict(os.environ, {"HC_SESSION": "default", "HC_SOCKET": "/run/foreign.sock",
                                     "HC_TERMINAL_SOCKET": "/run/foreign-terminal.sock", "HC_TERMINAL_ID": "t77"}):
            fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
            out = self.run_(runner, wait_ms=0)
            hd.collect_run(self.cwd, out["run_id"], 0, runner=runner)
            hd.stop_run(self.cwd, out["run_id"], runner=runner)
        leaked = [(cmd, k) for cmd, env in envs for k in hd.shepherdr.INHERITED_SOCKETS if k in env]
        self.assertEqual(leaked, [])
        self.assertIn([hd.PROJECTS_BIN, "--version"], [cmd for cmd, _ in envs])

    def test_v132_compatible_hc_patch_update_still_binds_and_runs(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.core_version = "hc 0.1.21"
        out = self.run_(fake)
        self.assertEqual((out["status"], self.receipt(out)["project_binding"]["core_version"]), ("completed", "hc 0.1.21"))
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v133_unknown_task_protocol_or_release_is_refused_before_any_mutation(self):
        def unknown_release(fake):
            original = fake.__call__
            return lambda cmd, **kw: (subprocess.CompletedProcess(cmd, 0, "usage: herdr-task [-h] COMMAND", "")
                                      if cmd[1:] == ["--help"] else original(cmd, **kw))

        cases = {"protocol 2": lambda fake: setattr(fake, "version", "2") or fake, "unrecognised release": unknown_release}
        for name, make in cases.items():
            with self.subTest(name), patch.dict(os.environ, {"HC_SESSION": "default"}):
                fake = FakeSessionProjects(on_prompt=write_result())
                with self.assertRaises(r.InputError):
                    self.run_(make(fake))
                ready = [cmd for _, cmd in fake.commands if cmd[1] == "ready"]
                self.assertEqual((fake.mutations(), ready, fake.prompts, hd.receipts(self.cwd)), ([], [], [], []))
        fake = FakeSessionProjects(after_status="working")
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, wait_ms=0)
            fake.version = "2"
            fake.commands.clear()
            with self.assertRaises(r.InputError):
                hd.stop_run(self.cwd, out["run_id"], runner=fake)
        self.assertEqual((fake.mutations(), fake.closed), ([], []))

    def test_v134_foreign_core_blocks_mutating_hc(self):
        fake = FakeSessionProjects(board_session="shepherdr", after_status="working")
        path = Path(os.environ["XDG_STATE_HOME"]) / "herdr-core/shepherdr/core.json"
        path.parent.mkdir(parents=True)
        path.write_bytes((SPIKE / "session/core_json_after_shepherdr.out").read_bytes())
        out = self.run_(fake, wait_ms=0)
        key = out["thread_id"]
        foreign = fake.add_unrelated_terminal("default")
        foreign.update(task=key, labels={"herdr.task": key}, cwd="/another/worktree")
        fake.hc_session = "default"
        fake.commands.clear()

        def runner(cmd, **kw):
            if cmd[:3] == [hd.HERDR_BIN, "server", "status"]:
                return subprocess.CompletedProcess(cmd, 0, (SPIKE / "session/status_default.out").read_text(), "")
            return fake(cmd, **kw)

        response = hd.stop_run(self.cwd, out["run_id"], runner=runner)
        self.assertEqual((response["status"], "other#1" in fake.sessions["default"], fake.closed),
                         ("delivery_uncertain", True, []))
        self.assertEqual(fake.mutations(), [])
        self.assertIn("error", response)

        # Release/cleanup also refuses when the live core mismatches core.json, with 0 mutations.
        rc = self.receipt(out)
        rc.update(status="completed", task_outcome="success", settled_contract=True)
        write_result()(fake, fake.prompts[0])
        src = Path(rc["worktree"]) / hd.RESULT_REL / rc["run_id"]
        for name in ("result.json", "result.md"):
            Path(rc["run_dir"], name).write_bytes((src / name).read_bytes())
        fake.commands.clear()
        rel = hd.release(rc, runner=runner)
        self.assertEqual((rel["status"], rc["release"], fake.mutations(), fake.closed),
                         ("delivery_uncertain", None, [], []))
        self.assertEqual(rc["last_observation"]["error"]["code"], "core_id_mismatch")

    def test_v135_headless_partial_stop_holds_admission(self):
        from bench_router import coordination
        fake = FakeSessionProjects(after_status="working")
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        key = out["thread_id"]
        fake.panes["second"] = {"address": "t2", "task": key, "labels": {"herdr.task": key}, "state": "live"}

        def runner(cmd, **kw):
            if cmd[:3] == [hd.HERDR_BIN, "kill", "t2"]:
                return subprocess.CompletedProcess(cmd, 1, "", "synthetic kill failure")
            return fake(cmd, **kw)

        self.assertEqual(hd.stop_run(self.cwd, out["run_id"], runner=runner)["status"], "delivery_uncertain")
        done = hd.collect_run(self.cwd, out["run_id"], 0, runner=runner)
        rc = self.receipt(done)
        active = coordination.load(done["coordination_key"])["active"]
        self.assertEqual((rc["process_exited"], active, fake.panes["second"]["state"]), (False, True, "live"))

        # Admission is released once the remaining recorded terminal also has exit evidence.
        del fake.panes["second"]
        done2 = hd.collect_run(self.cwd, out["run_id"], 0, runner=runner)
        self.assertEqual((self.receipt(done2)["process_exited"], coordination.load(done2["coordination_key"])["active"]),
                         (True, False))

    def test_v136_pre_port_running_receipt_collects_without_mutations(self):
        fake = FakeSessionProjects(on_prompt=write_result())
        fake.core_version = "hc 0.1.20"
        out = self.run_(fake, wait_ms=0)
        rc = self.receipt(out)
        del rc["project_binding"]["core_id"]
        hd.save(rc)
        fake.commands.clear()
        done = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((done["status"], done["last_observation"]["note"]), ("completed", None))
        self.assertEqual(fake.mutations(), [])

        # Mutating calls remain refused on a receipt without core_id.
        fake2 = FakeSessionProjects(after_status="working")
        fake2.core_version = "hc 0.1.20"
        out2 = self.run_(fake2, self.task(task_id="t2"), wait_ms=0)
        rc2 = self.receipt(out2)
        del rc2["project_binding"]["core_id"]
        hd.save(rc2)
        fake2.commands.clear()
        self.assertEqual(hd.stop_run(self.cwd, out2["run_id"], runner=fake2)["status"], "delivery_uncertain")
        with self.assertRaises(r.InputError):
            hd.tell_run(self.cwd, out2["run_id"], "hi", runner=fake2)
        with self.assertRaises(r.InputError):
            hd.resume_run(self.cwd, out2["run_id"], runner=fake2)
        self.assertEqual((fake2.mutations(), fake2.closed, fake2.tells), ([], [], []))

    def test_v137_headless_lost_start_recovers_terminal_and_collects(self):
        fake = FakeSessionProjects(after_status="working")
        fake.core_version = "hc 0.1.20"
        fake.on_run = headless_cli()
        fake.start_error = True
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        self.assertIsNone(self.receipt(out).get("terminal_id"))
        self.assertEqual(fake.panes[out["thread_id"]]["address"], "t1")
        fake.commands.clear()
        done = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((done["status"], done["last_observation"]["note"]), ("completed", None))

    def test_v138_headless_fast_exit_found_via_all_or_get(self):
        fake = FakeSessionProjects(after_status="working")
        fake.core_version = "hc 0.1.20"

        def finish(board, cmd):
            headless_cli()(board, cmd)
            next(iter(board.panes.values()))["state"] = "finished"

        fake.on_run = finish
        core = fake._core
        empty = (SPIKE / "stop/ls_live_t0.out").read_text()

        def core_hides_finished(argv):
            if argv[0] == "ls" and "--all" not in argv and fake.panes:
                return subprocess.CompletedProcess(argv, 0, empty, "")
            return core(argv)

        fake._core = core_hides_finished
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        rc = self.receipt(out)
        self.assertTrue(Path(rc["run_dir"], "exit_code").exists())
        done = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((done["status"], done["last_observation"]["note"]), ("completed", None))

    def test_v139_interactive_finished_terminal_collects_valid_result(self):
        fake = FakeSessionProjects(after_status="working", on_prompt=write_result())
        fake.core_version = "hc 0.1.20"
        out = self.run_(fake, wait_ms=0)
        fake.panes[out["thread_id"]]["state"] = "finished"
        fake.detail_updates["live"] = []
        done = hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        self.assertEqual((done["status"], done["task_outcome"], done["last_observation"]["note"]),
                         ("completed", "success", None))

    def test_v140_native_collect_uses_lost_create_lookup(self):
        fake = FakeSessionProjects(after_status="working")
        fake.add_error = True
        out = self.run_(fake, wait_ms=0)
        fake.commands.clear()

        def runner(cmd, **kw):
            if cmd[:2] == [hd.PROJECTS_BIN, "list"]:
                return fake._ok({"tasks": list(fake.tasks.values())})
            return fake(cmd, **kw)

        done = hd.collect_run(self.cwd, out["run_id"], 0, runner=runner)
        self.assertEqual((done["thread_id"], fake.mutations()), ("repo#1", []))

    def _show_runner(self, fake, fail_shows, other_title=False):
        """Runner whose first `fail_shows` herdr-task show calls exit 1 (None: all of them)."""
        state = {"n": 0}

        def runner(cmd, **kw):
            if cmd[:2] == [hd.PROJECTS_BIN, "show"]:
                state["n"] += 1
                if fail_shows is None or state["n"] <= fail_shows:
                    return subprocess.CompletedProcess(cmd, 1, "", '{"error": "couldn\'t start fd (Permission denied)"}')
                if other_title:
                    return fake._ok({**fake._row(fake.tasks[cmd[2]]), "title": "br-other"})
            return fake(cmd, **kw)
        return runner

    def test_v240_collect_keeps_waiting_after_one_failed_show(self):
        fake = FakeSessionProjects(after_status="working")
        out = self.run_(fake, wait_ms=0)
        done = hd.collect_run(self.cwd, out["run_id"], 60000, runner=self._show_runner(fake, 1))  # hd.time ticks 1 per call
        self.assertNotEqual(done["status"], "delivery_uncertain")
        self.assertEqual(done["delivery_state"], "activity_observed")

    def test_v241_collect_still_failing_at_budget_end_is_uncertain_naming_the_call(self):
        fake = FakeSessionProjects(after_status="working")
        out = self.run_(fake, wait_ms=0)
        done = hd.collect_run(self.cwd, out["run_id"], 1500, runner=self._show_runner(fake, None))
        note = done["last_observation"]["note"]
        self.assertEqual(done["status"], "delivery_uncertain")
        self.assertIn("Shepherdr task lookup failed", note)
        self.assertNotIn("identity differs", note)

    def test_v242_collect_identity_mismatch_returns_uncertain_at_once(self):
        fake = FakeSessionProjects(after_status="working")
        out = self.run_(fake, wait_ms=0)
        started = time.monotonic()
        done = hd.collect_run(self.cwd, out["run_id"], 30000, runner=self._show_runner(fake, 0, other_title=True))
        self.assertEqual(done["status"], "delivery_uncertain")
        self.assertIn("identity differs", done["last_observation"]["note"])
        self.assertLess(time.monotonic() - started, 10)

    def test_v243_failed_show_still_fails_closed_for_stop_run(self):
        fake = FakeSessionProjects(after_status="working")
        out = self.run_(fake, wait_ms=0)
        with self.assertRaises(r.InputError) as ctx:
            hd.stop_run(self.cwd, out["run_id"], runner=self._show_runner(fake, None))
        self.assertIsInstance(ctx.exception, hd.shepherdr.BoardCallError)
        self.assertIn("Shepherdr task lookup failed", str(ctx.exception))

    def test_v244_failed_lost_create_list_keeps_waiting_and_names_the_call(self):
        fake = FakeSessionProjects(after_status="working")
        fake.add_error = True
        out = self.run_(fake, wait_ms=0)

        def runner(cmd, **kw):
            if cmd[:2] == [hd.PROJECTS_BIN, "list"]:
                return subprocess.CompletedProcess(cmd, 1, "", "synthetic list failure")
            return fake(cmd, **kw)

        done = hd.collect_run(self.cwd, out["run_id"], 1500, runner=runner)
        self.assertEqual(done["status"], "delivery_uncertain")
        self.assertIn("Shepherdr task list failed", done["last_observation"]["note"])

    def test_v141_resume_persists_resume_attempted_before_call(self):
        fake = FakeSessionProjects(on_prompt=write_result())
        out = self.run_(fake)
        seen_before_resume = []
        resume_calls = 0

        def runner(cmd, **kw):
            nonlocal resume_calls
            if cmd[:2] == [hd.PROJECTS_BIN, "resume"]:
                resume_calls += 1
                seen_before_resume.append(self.receipt(out).get("resume_attempted"))
                raise subprocess.TimeoutExpired(cmd, 15)
            return fake(cmd, **kw)

        with self.assertRaises(r.InputError):
            hd.resume_run(self.cwd, out["run_id"], runner=runner)
        rc = self.receipt(out)
        self.assertEqual((seen_before_resume, rc.get("resume_attempted"), rc["status"], resume_calls),
                         ([True], True, "delivery_uncertain", 1))
        # Lost resume response must never replay herdr-task resume.
        with self.assertRaisesRegex(r.InputError, "reconcile manually"):
            hd.resume_run(self.cwd, out["run_id"], runner=runner)
        self.assertEqual(resume_calls, 1)

    def _linked_worktree(self):
        """A task cwd that is a linked git worktree; Shepherdr (store.locate) files its cards under the main checkout."""
        linked = os.path.join(os.path.realpath(self.tmp.name) + "-linked")
        subprocess.run(["git", "-C", self.cwd, "worktree", "add", "-q", "-b", "side", linked], check=True, capture_output=True)
        self.addCleanup(shutil.rmtree, linked, True)
        return linked

    def _main_checkout_board(self, fake):
        """Wrap fake like real herdr-task: --folder resolves to the main checkout; list without --folder shows none."""
        lists = []

        def runner(cmd, **kw):
            cmd = list(cmd)
            if cmd[0] == hd.PROJECTS_BIN and "--folder" in cmd:
                cmd[cmd.index("--folder") + 1] = self.cwd
            if cmd[:2] == [hd.PROJECTS_BIN, "list"]:
                lists.append(cmd)
                rows = list(fake.tasks.values()) if "--folder" in cmd else []
                return fake._ok({"folder": self.cwd, "tasks": rows})
            return fake(cmd, **kw)
        return runner, lists

    def test_v142_linked_worktree_cwd_confirms_add_on_main_checkout(self):
        linked = self._linked_worktree()
        fake = FakeSessionProjects(after_status="working")
        runner, _ = self._main_checkout_board(fake)
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        out = hd.dispatch(self.task(cwd=linked), self.cfg, MAPPING, None, [], session="default", runner=runner, which=which,
                          profile_id="a", selection_mode="orchestrator_pinned", wait_ms=0)
        self.assertEqual((out["status"], out["thread_id"], len(fake.adds)), ("timed_out", "repo#1", 1))

    def test_v143_linked_worktree_lost_add_found_by_lookup(self):
        linked = self._linked_worktree()
        fake = FakeSessionProjects(after_status="working")
        fake.add_error = True
        runner, lists = self._main_checkout_board(fake)
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        out = hd.dispatch(self.task(cwd=linked), self.cfg, MAPPING, None, [], session="default", runner=runner, which=which,
                          profile_id="a", selection_mode="orchestrator_pinned", wait_ms=0)
        fake.commands.clear()
        done = hd.collect_run(linked, out["run_id"], 0, runner=runner)
        self.assertEqual((done["thread_id"], fake.mutations()), ("repo#1", []))
        self.assertTrue(lists and all("--folder" in c for c in lists))

    def test_message_log_survives_unicode_line_separator(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = {"run_dir": tmp}
            hd._log_event(rc, {"state": "sent", "text": "pasted\u2028text"})
            hd._log_event(rc, {"state": "stop_sent"})
            self.assertEqual([e["state"] for e in hd._events(rc)], ["sent", "stop_sent"])

    def test_prompt_size_limit(self):
        with self.assertRaises(r.InputError):
            self.run_(FakeProjects(), self.task(prompt="x" * hd.MAX_PROMPT_ARG_BYTES))

    def test_prepare_repo_rejects_non_git_without_writes(self):
        from bench_router import parallel
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "hello.txt"
            source.write_text("private data")
            with self.assertRaises(r.InputError):
                parallel.prepare_repo(tmp)
            self.assertFalse((Path(tmp) / ".git").exists())
            self.assertEqual(source.read_text(), "private data")

    def test_prepare_repo_rejects_unborn_repo_without_staging(self):
        from bench_router import parallel
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "-C", tmp, "init", "-q"], check=True)
            source = Path(tmp) / "hello.txt"
            source.write_text("private data")
            with self.assertRaises(r.InputError):
                parallel.prepare_repo(tmp)
            staged = subprocess.run(["git", "-C", tmp, "diff", "--cached", "--name-only"], capture_output=True, text=True, check=True)
            self.assertEqual(staged.stdout, "")
            self.assertEqual(source.read_text(), "private data")

    def test_prepare_repo_fails_when_git_missing(self):
        from bench_router import parallel
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(parallel.shutil, "which", return_value=None):
                with self.assertRaisesRegex(r.InputError, "git is not installed"):
                    parallel.prepare_repo(tmp)

    def _killed(self, backend, execute=None, task_id="t1"):
        """Dispatch whose process dies between saving the receipt and execute starting anything."""
        t = self.task(task_id=task_id, execution="headless")
        with patch.object(hd, "execute", side_effect=execute or KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.run_(FakeProjects(), t, backend=backend, wait_ms=0)
        rc, = [x for x in hd.receipts(self.cwd) if x["task_id"] == task_id]
        self.assertEqual((rc["status"], rc["delivery_state"]), ("dispatching", "not_attempted"))
        return rc

    def test_v198_killed_before_execute_settles_and_frees_the_cwd(self):
        from bench_router import parallel
        for i, backend in enumerate((hd.LOCAL_BACKEND, hd.EXTERNAL_BACKEND, hd.BACKEND)):
            rc = self._killed(backend, task_id=f"k{i}")
            self.assertEqual(coordination.inspect()["active"], 1)
            # a dead Shepherdr dispatch submitted nothing, so collect must not need a live core
            out = hd.collect_run(self.cwd, rc["run_id"], 0, runner=None if backend == hd.BACKEND else subprocess.run)
            self.assertEqual((out["status"], self.receipt(out)["process_exited"]), ("execution_failed", True), backend)
            self.assertIn("nothing submitted", out["last_observation"]["note"])
            self.assertEqual(coordination.inspect()["active"], 0)
            self.assertNotEqual(parallel.prune(self.cwd, dry_run=True)["status"], "skipped")
        nxt = self.run_(FakeProjects(), self.task(task_id="next"), backend=hd.EXTERNAL_BACKEND, w=lambda _: None)
        self.assertEqual(nxt["status"], "handed_off")  # not blocked by unresolved_run

    def test_v199_killed_herdr_tui_with_a_workspace_stays_unsettled(self):
        rc = self._killed(hd.TUI_BACKEND, task_id="bare")
        self.assertEqual(hd.collect_run(self.cwd, rc["run_id"], 0)["status"], "execution_failed")

        def made_workspace(rc, *a, **kw):
            rc["workspace_id"] = "w9"
            hd.save(rc)
            raise KeyboardInterrupt
        rc = self._killed(hd.TUI_BACKEND, made_workspace, task_id="ws")
        out = hd.collect_run(self.cwd, rc["run_id"], 0)
        self.assertEqual(out["status"], "delivery_uncertain")
        self.assertIn("close herdr workspace w9", out["last_observation"]["note"])
        rec, = [x for x in coordination.inspect()["records"] if x["active"]]
        self.assertEqual(rec["reference"]["run_id"], rc["run_id"])  # admission stays held
        blocked = self.run_(FakeProjects(), self.task(task_id="next"), backend=hd.EXTERNAL_BACKEND, w=lambda _: None)
        self.assertEqual(blocked["status"], "conflict")  # the held admission still blocks the cwd

    def test_v200_cli_collect_unknown_status_exits_11(self):
        from bench_router import cli
        weird = {"schema_version": r.SCHEMA_VERSION, "status": "brand_new_status", "run_id": "x"}
        with patch.object(hd, "collect_run", return_value=weird), patch("builtins.print") as printed:
            code = cli.main(["collect", "--cwd", self.cwd, "--run-id", "x"])
        self.assertEqual(code, 11)
        self.assertEqual(json.loads(printed.call_args[0][0])["status"], "brand_new_status")

    def test_v245_capabilities_gate_and_report_optional_operations(self):
        self.assertEqual(hd.capabilities({"backend": hd.BACKEND}), ["resume", "tell"])
        self.assertEqual(hd.capabilities({"backend": hd.TUI_BACKEND}), ["tell"])
        for rc in ({"backend": hd.BACKEND, "execution": "headless"}, {"backend": hd.LOCAL_BACKEND},
                   {"backend": hd.EXTERNAL_BACKEND}, {}):
            self.assertEqual(hd.capabilities(rc), [])
        hd._require({"backend": hd.TUI_BACKEND}, "tell")
        with self.assertRaisesRegex(r.InputError, r"resume: not supported .*supports: collect, stop, tell"):
            hd._require({"backend": hd.TUI_BACKEND}, "resume")
        with self.assertRaisesRegex(r.InputError, "tell: not supported by this headless"):
            hd._require({"backend": hd.BACKEND, "execution": "headless"}, "tell")
        self.enterContext(patch.dict(os.environ, {"BENCH_ROUTER_ACP_CLAUDE": "", "BENCH_ROUTER_ACP_CODEX": ""}))
        support = hd.runner_support(lambda name: None)
        self.assertEqual({n: s["available"] for n, s in support.items()},
                         {"herdr": False, "herdr-tui": False, "local": True, "acp": False, "external": True})
        self.assertTrue(hd.runner_support(lambda name: "/bin/npx" if name == "npx" else None)["acp"]["available"])
        self.assertEqual(support["herdr"]["capabilities"], ["resume", "tell"])
        self.assertTrue(hd.runner_support(lambda name: "/bin/x")["herdr"]["available"])

    def _acp(self, gate=None, refuse=None):
        """Run fake_acp.py as the ACP agent for kind claude; returns the path of its call log."""
        self.enterContext(patch.object(hd, "time", time))  # a real process needs real waiting
        log = Path(self.tmp.name) / "fake_acp.log"
        self.enterContext(patch.dict(os.environ, {"FAKE_ACP_LOG": str(log), "FAKE_ACP_GATE": gate or "",
                                                  "FAKE_ACP_REFUSE": refuse or "",
                                                  "BENCH_ROUTER_ACP_CLAUDE": ""}))  # else the fake is bypassed
        from bench_router import acp
        self.enterContext(patch.dict(acp.AGENTS, {"claude": ([sys.executable, str(Path(__file__).parent / "fake_acp.py")],
                                                             ["--never-ask"], "full", None)}))
        return log

    def test_v283_acp_adapter_command_is_overridable_by_environment(self):
        from bench_router import acp
        claude, agy = {"kind": "claude"}, {"kind": "agy"}
        default = acp.AGENTS["claude"][0]
        with patch.dict(os.environ, {"BENCH_ROUTER_ACP_CLAUDE": "  ", "BENCH_ROUTER_ACP_AGY": "other"}):
            self.assertEqual(acp.spec({}, claude, "m", None)["agent"], default)  # blank keeps the default
            self.assertEqual(acp.spec({}, agy, "m", None)["agent"], ["agy", "acp"])  # agy has no override
        with patch.dict(os.environ, {"BENCH_ROUTER_ACP_CLAUDE": "'/opt/my tools/claude-agent-acp' --x"}):
            self.assertEqual(acp.spec({}, claude, "m", None)["agent"], ["/opt/my tools/claude-agent-acp", "--x"])
            self.assertEqual(acp.probe(claude, lambda name: None), "acp_launcher_not_found")
            self.assertIsNone(acp.probe(claude, lambda name: name if name == "/opt/my tools/claude-agent-acp" else None))
        with patch.dict(os.environ, {"BENCH_ROUTER_ACP_CLAUDE": "'unclosed"}):
            with self.assertRaisesRegex(r.InputError, "BENCH_ROUTER_ACP_CLAUDE"):
                acp.probe(claude, lambda name: None)

    def test_v285_acp_check_applies_each_profile_without_a_prompt(self):
        from bench_router import acp
        log = self._acp(refuse="bad")
        row = lambda pid, args, **kw: {"id": pid, "kind": "claude", "args": args, **kw}
        profiles = [row("a", ["--model", "m", "--effort", "high"]), row("b", ["--model", "bad"]),
                    row("c", ["--model", "m"], enabled=False), row("d", ["--other", "x"]),
                    {"id": "e", "kind": "gemini", "args": []}]
        [entry] = acp.check(profiles, hd.model_effort)
        self.assertEqual((entry["kind"], entry["checked"], entry["accepted"]), ("claude", 3, 1), entry)
        self.assertEqual([x["profile"] for x in entry["failed"]], ["d", "b"])
        self.assertIn("unknown value bad", entry["failed"][1]["error"])
        self.assertNotIn("prompt", log.read_text("utf-8"))
        [missing] = acp.check(profiles, hd.model_effort, which=lambda name: None)
        self.assertEqual((missing["error"], missing["accepted"]), ("acp_launcher_not_found", 0))

    def test_v286_host_settings_come_from_the_config_folder_never_a_project_env(self):
        from bench_router import acp
        config, project = Path(self.tmp.name) / "cfg", Path(self.tmp.name) / "project"
        config.mkdir()
        project.mkdir()
        (config / "env").write_text('export BENCH_ROUTER_ACP_CLAUDE="host-adapter --x"\n', encoding="utf-8")
        (project / ".env").write_text("BENCH_ROUTER_ACP_CODEX=planted\nBENCH_ROUTER_CODEXBAR=planted\n", encoding="utf-8")
        self.addCleanup(r._host_settings.clear)
        with patch.dict(os.environ):
            for name in r.HOST_KEYS:
                os.environ.pop(name, None)
            r.load_host_settings(config)
            self.assertEqual(acp.command("claude"), ["host-adapter", "--x"])
            self.assertEqual(acp.command("codex"), acp.AGENTS["codex"][0])
            self.assertFalse(set(r.HOST_KEYS) & set(r.env_with_dotenv(config, project)))
            os.environ["BENCH_ROUTER_ACP_CLAUDE"] = ""  # the environment wins, even blank
            self.assertEqual(acp.command("claude"), acp.AGENTS["claude"][0])

    def _answer(self, out, option):
        """Answer the waiting request; collect must not report it again while the host picks the answer up."""
        from bench_router import acp
        rc = self.receipt(out)
        self.assertIsNotNone(acp.pending(rc))
        self.assertEqual(hd.answer_run(self.cwd, out["run_id"], option)["status"], "sent")
        self.assertIsNone(acp.pending(rc))
        return self._settle(out)

    def _settle(self, out):
        for _ in range(100):
            res = hd.collect_run(self.cwd, out["run_id"], 0)
            if res["status"] not in ("timed_out", "delivery_uncertain"):
                return res
            time.sleep(0.1)
        return res

    def test_v246_acp_interactive_run_waits_for_answer_and_queues_tell(self):
        gate = Path(self.tmp.name) / "go"
        log = self._acp(gate=str(gate))
        out = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self.assertEqual((out["backend"], out["capabilities"]), (hd.ACP_BACKEND, ["answer", "cancel", "tell"]))  # live: no resume or fork yet
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "second turn")["status"], "queued")
        gate.touch()
        res = self._settle(out)
        self.assertEqual((res["status"], res["diagnostic_tail"]), ("blocked", "write result 1: no (reject_once), yes (allow_once)"))
        with self.assertRaisesRegex(r.InputError, "must be one of"):
            hd.answer_run(self.cwd, out["run_id"], "maybe")
        res = self._answer(out, "yes")
        self.assertEqual((res["status"], res["diagnostic_tail"]), ("blocked", "write result 2: no (reject_once), yes (allow_once)"))
        res = self._answer(out, "no")
        self.assertEqual((res["status"], res["task_outcome"]), ("completed", "success"), res["last_observation"])
        self.assertNotIn("diagnostic_tail", self.receipt(res))
        calls = [json.loads(x) for x in log.read_text("utf-8").splitlines()]
        self.assertEqual(calls[0]["argv"], [])  # an interactive run keeps the user's permission settings
        self.assertEqual([c["config"] for c in calls if "config" in c], [["model", "m"], ["effort", "high"]])
        self.assertEqual([c["prompt"][:11] for c in calls if "prompt" in c][1], "second turn")
        self.assertEqual([c["permission"]["optionId"] for c in calls if "permission" in c], ["yes", "no"])
        self.assertEqual([e["state"] for e in hd._events(self.receipt(res))], ["queued", "answered", "delivered", "answered"])
        self.assertIn("[acp] turn ended: end_turn", (Path(self.receipt(res)["run_dir"]) / "output.log").read_text("utf-8"))
        self.assertEqual(res["capabilities"], ["fork", "resume"])  # settled
        with self.assertRaisesRegex(r.InputError, "tell: not supported .*supports: collect, stop, fork, resume"):
            hd.tell_run(self.cwd, out["run_id"], "too late")
        with self.assertRaisesRegex(r.InputError, "answer: not supported"):
            hd.answer_run(self.cwd, out["run_id"], "yes")

    def test_v250_acp_cancel_ends_the_turn_and_the_session_takes_the_queued_message(self):
        from bench_router import acp
        log = self._acp(gate=str(Path(self.tmp.name) / "never"))
        out = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self.assertEqual(self._settle(out)["status"], "blocked")
        hd.answer_run(self.cwd, out["run_id"], "yes")  # turn 1 then works until cancelled
        hd.tell_run(self.cwd, out["run_id"], "corrected task")
        sent = hd.cancel_run(self.cwd, out["run_id"])
        self.assertEqual((sent["status"], sent["turn"], sent["queued"]), ("sent", 1, 1))
        res = self._settle(out)
        self.assertEqual((res["status"], res["diagnostic_tail"][:14]), ("blocked", "write result 2"))
        self.assertEqual(hd.cancel_run(self.cwd, out["run_id"])["queued"], 0)  # cancels while a permission waits
        self.assertIsNone(acp.pending(self.receipt(out)))
        res = self._settle(out)
        self.assertEqual(res["status"], "execution_failed")  # nothing was queued after the cancelled turn
        calls = [json.loads(x) for x in log.read_text("utf-8").splitlines()]
        self.assertEqual([c["prompt"] for c in calls if "prompt" in c][1], "corrected task")
        self.assertEqual([c["permission"] for c in calls if "permission" in c],
                         [{"outcome": "selected", "optionId": "yes"}, {"outcome": "cancelled"}])
        self.assertEqual([c["cancel"] for c in calls if "cancel" in c], [1, 2])
        self.assertEqual([e["state"] for e in hd._events(self.receipt(res))],
                         ["answered", "queued", "cancel_requested", "delivered", "cancel_requested"])
        self.assertEqual((Path(self.receipt(res)["run_dir"]) / "output.log").read_text("utf-8").count("turn ended: cancelled"), 2)
        with self.assertRaisesRegex(r.InputError, "cancel: not supported"):
            hd.cancel_run(self.cwd, out["run_id"])

    def test_v251_acp_resume_reopens_a_settled_run_for_tell(self):
        from bench_router import acp
        from bench_router import coordination as co
        log = self._acp()
        out = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self.assertEqual(self._settle(out)["status"], "blocked")
        self.assertEqual(self._answer(out, "yes")["status"], "completed")
        key = co.key_for(self.receipt(out))
        self.assertFalse(co.load(key)["active"])
        with self.assertRaisesRegex(r.InputError, "supports: collect, stop, fork, resume"):
            hd.tell_run(self.cwd, out["run_id"], "too late")
        with patch.object(co, "MAX_ACTIVE", 0), self.assertRaisesRegex(r.InputError, "active task limit"):
            hd.resume_run(self.cwd, out["run_id"])
        other, _ = co.reserve(self.task(task_id="other"), hd.ACP_BACKEND, {"runner": hd.ACP_BACKEND})
        with self.assertRaisesRegex(r.InputError, "workspace overlaps"):  # another active task writes in this cwd
            hd.resume_run(self.cwd, out["run_id"])
        co.discard(other["key"])
        got = hd.resume_run(self.cwd, out["run_id"])
        self.assertEqual((got["status"], got["resumed"]["session_id"], got["task_outcome"]), ("timed_out", "s1", None))
        self.assertTrue(co.load(key)["active"])  # holds an admission slot again
        self.assertEqual(got["capabilities"], ["answer", "cancel", "tell"])
        with self.assertRaisesRegex(r.InputError, "resume: not supported"):
            hd.resume_run(self.cwd, out["run_id"])
        self.assertEqual(hd.tell_run(self.cwd, out["run_id"], "follow-up")["status"], "queued")
        self.assertEqual(self._settle(out)["diagnostic_tail"][:14], "write result 1")  # the new agent process counts from 1
        res = self._answer(out, "yes")
        self.assertEqual((res["status"], res["task_outcome"]), ("completed", "success"), res["last_observation"])
        self.assertFalse(co.load(key)["active"])
        with patch.object(acp, "RESUME_IDLE_S", 0.3):  # no tell: the session closes again, the result stays valid
            hd.resume_run(self.cwd, out["run_id"])
        res = self._settle(out)
        self.assertEqual((res["status"], self.receipt(res)["exit_code"]), ("completed", "0"), res["last_observation"])
        calls = [json.loads(x) for x in log.read_text("utf-8").splitlines()]
        self.assertEqual([c["resume"] for c in calls if "resume" in c], ["s1", "s1"])
        self.assertEqual([c["prompt"] for c in calls if "prompt" in c][1:], ["follow-up"])
        self.assertEqual([e["state"] for e in hd._events(self.receipt(res))],
                         ["answered", "resumed", "queued", "delivered", "answered", "resumed"])
        self.assertEqual((Path(self.receipt(res)["run_dir"]) / "output.log").read_text("utf-8").count("[acp] resumed session s1"), 2)

    def test_v264_failed_terminal_lookup_is_reported_not_raised(self):
        fake = FakeProjects(after_status="working")
        fake.start_error = True  # headless start response lost: collect has to find the terminal
        out = self.run_(fake, self.task(execution="headless"), wait_ms=0)
        fake.start_error, fake.pane_error = False, "core lookup timeout"
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "delivery_uncertain")

    def test_v268_stop_before_a_card_exists_is_refused_not_raised(self):
        fake = FakeSessionProjects(after_status="working")
        fake.add_error = True  # no card was confirmed, so there is nothing to stop yet
        out = self.run_(fake, wait_ms=0)
        with self.assertRaisesRegex(r.InputError, "no board task yet"):
            hd.stop_run(self.cwd, out["run_id"], runner=fake)

    @staticmethod
    def _fails_once(fake, call, armed=lambda: True):
        failed = []
        def runner(cmd, **kw):
            if cmd[:2] == call and armed() and not failed:
                failed.append(cmd)
                return subprocess.CompletedProcess(cmd, 1, "", "transient core timeout")
            return fake(cmd, **kw)
        return runner

    def test_v265_one_failed_core_call_does_not_end_a_waiting_collect(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake, self.task(constraints={"timeout_ms": 600000}), wait_ms=0)
        got = hd.collect_run(self.cwd, out["run_id"], 60000, runner=self._fails_once(fake, [hd.HERDR_BIN, "get"]))
        self.assertEqual(got["status"], "timed_out")  # kept polling a working agent after the hiccup

    def test_v269_one_failed_core_call_after_resume_is_not_an_identity_mismatch(self):
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(fake)
        self.assertEqual(out["status"], "completed")
        resumed = []
        flaky = self._fails_once(fake, [hd.HERDR_BIN, "ls"], lambda: bool(resumed))
        def runner(cmd, **kw):
            resumed.extend([1] if cmd[:2] == [hd.PROJECTS_BIN, "resume"] else [])
            return flaky(cmd, **kw)
        hd.resume_run(self.cwd, out["run_id"], runner=runner)
        self.assertEqual(self.receipt(out)["identity"], "unverified")
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v266_failed_observation_leaves_a_settled_run_settled(self):
        from bench_router import coordination as co
        fake = FakeProjects(after_status="idle")  # the turn ended without result files
        out = self.run_(fake)
        self.assertEqual(out["status"], "result_invalid")
        shows = []
        def down(cmd, **kw):
            if cmd[:2] == [hd.PROJECTS_BIN, "show"]:
                shows.append(cmd)
                return subprocess.CompletedProcess(cmd, 1, "", "board unavailable")
            return fake(cmd, **kw)
        got = hd.collect_run(self.cwd, out["run_id"], 60000, runner=down)
        self.assertEqual((got["status"], co.inspect()["active"]), ("result_invalid", 0))
        self.assertEqual(len(shows), 1)  # nothing to wait for: the wait budget is not spent on a settled run
        self.assertIn("board unavailable", got["last_observation"]["note"])
        with patch.object(hd, "_checked_runner", side_effect=r.InputError("core binding differs")):
            hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)
        rc = self.receipt(out)
        self.assertEqual((rc["status"], rc["last_observation"]["note"]), ("result_invalid", "core binding differs"))

    def test_v267_rerunning_a_fork_collects_its_own_run(self):
        self._acp()
        src = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self._settle(src)
        self._answer(src, "yes")
        t, fork = self.task(task_id="f1", prompt="try variant one"), (self.cwd, src["run_id"])
        out = self.run_(FakeProjects(), t, backend=hd.ACP_BACKEND, wait_ms=0, fork=fork)
        again = self.run_(FakeProjects(), t, backend=hd.ACP_BACKEND, wait_ms=0, fork=fork)
        self.assertEqual((again["run_id"], again["status"] != "conflict"), (out["run_id"], True), again)
        self._settle(out)
        self._answer(out, "yes")
        Path(src["receipt_path"]).unlink()  # the source was pruned: the recorded fork is still this run's
        again = self.run_(FakeProjects(), t, backend=hd.ACP_BACKEND, wait_ms=0, fork=fork)
        self.assertEqual((again["run_id"], again["status"]), (out["run_id"], "completed"), again)
        with self.assertRaisesRegex(r.InputError, "no receipt"):  # another source is still checked
            self.run_(FakeProjects(), t, backend=hd.ACP_BACKEND, wait_ms=0, fork=(self.cwd, "0" * 8 + "-0000-4000-8000-" + "0" * 12))

    def _rpc_call(self, code, ask=False, before=lambda rd: None, wait_s=10):
        """session/prompt against an inline agent script -> (result or exception, the Rpc, still blocked)."""
        import contextlib
        import io
        import threading
        from bench_router import acp
        rd = Path(self.tmp.name) / "rpc"
        rd.mkdir()
        (rd / "agent.py").write_text(code, "utf-8")
        rpc = acp.Rpc([sys.executable, str(rd / "agent.py")], str(rd), subprocess.DEVNULL, rd, ask)
        self.addCleanup(rpc.p.wait)
        self.addCleanup(rpc.p.kill)
        rpc.sid, rpc.turn = "s", 1
        before(rd)
        got = []
        def call():
            try:
                got.append(rpc.call("session/prompt", {}))
            except Exception as e:
                got.append(e)
        with contextlib.redirect_stdout(io.StringIO()):
            th = threading.Thread(target=call, daemon=True)
            th.start()
            th.join(wait_s)
        return (got[0] if got else None), rpc, th.is_alive()

    def test_v270_acp_cancel_reaches_an_agent_that_keeps_streaming(self):
        from bench_router import acp
        code = """import json, sys, threading, time
req, cancelled = json.loads(sys.stdin.readline()), threading.Event()
threading.Thread(target=lambda: [cancelled.set() for x in sys.stdin if "session/cancel" in x], daemon=True).start()
t0 = time.time()
while time.time() - t0 < 2 and not cancelled.is_set():  # never silent for the 0.2 s the host used to wait for
    print(json.dumps({"jsonrpc": "2.0", "method": "session/update", "params": {"update": {}}}), flush=True)
    time.sleep(0.02)
stop = "cancelled" if cancelled.is_set() else "end_turn"
print(json.dumps({"jsonrpc": "2.0", "id": req["id"], "result": {"stopReason": stop}}), flush=True)
"""
        got, rpc, _ = self._rpc_call(code, before=lambda rd: (rd / acp.CANCEL).write_text("1", "utf-8"))
        self.assertEqual((got, rpc.cancel_sent), ({"stopReason": "cancelled"}, True))

    def test_v271_acp_host_ends_the_call_when_the_agent_garbles_or_dies(self):
        from bench_router import acp
        garbled = "import sys; sys.stdout.buffer.write(b'\\xff\\n123\\n'); sys.stdout.flush()"
        got, _, blocked = self._rpc_call(garbled, wait_s=5)
        self.assertFalse(blocked)
        self.assertRegex(str(got), "agent exited")
        shutil.rmtree(Path(self.tmp.name) / "rpc")
        asks_then_dies = """import json, sys
sys.stdin.readline()
print(json.dumps({"jsonrpc": "2.0", "id": "p1", "method": "session/request_permission", "params": {
    "toolCall": {"title": "rm"}, "options": [{"optionId": "yes", "kind": "allow_once", "name": "Y"}]}}), flush=True)
"""
        got, rpc, blocked = self._rpc_call(asks_then_dies, ask=True, wait_s=5)
        self.assertFalse(blocked)  # nobody is left to answer: the wait ends and the request is withdrawn
        self.assertIsInstance(got, acp.AcpError)
        self.assertRegex(str(got), "agent exited")
        self.assertFalse((Path(self.tmp.name) / "rpc" / acp.PENDING).exists())

    def test_v261_acp_cancelled_follow_up_turn_does_not_settle_from_the_earlier_result(self):
        self._acp()
        out = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self.assertEqual(self._settle(out)["status"], "blocked")
        self.assertEqual(self._answer(out, "yes")["status"], "completed")  # turn 1 left valid result files
        hd.resume_run(self.cwd, out["run_id"])
        hd.tell_run(self.cwd, out["run_id"], "follow-up")
        self.assertEqual(self._settle(out)["status"], "blocked")
        self.assertEqual(hd.cancel_run(self.cwd, out["run_id"])["queued"], 0)  # nothing queued: the run ends
        res = self._settle(out)
        self.assertEqual((res["status"], res["task_outcome"], self.receipt(res)["exit_code"]),
                         ("execution_failed", None, "2"), res["last_observation"])

    def test_v279_acp_resume_that_fails_before_a_turn_keeps_the_earlier_result(self):
        self._acp()
        out = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self._settle(out)
        self.assertEqual(self._answer(out, "yes")["status"], "completed")
        with patch.dict(os.environ, {"FAKE_ACP_REFUSE": "m"}):
            hd.resume_run(self.cwd, out["run_id"])
        res = self._settle(out)
        self.assertEqual((res["status"], res["task_outcome"], self.receipt(res)["exit_code"]),
                         ("completed", "success", "1"), res["last_observation"])

    def test_v278_failed_poll_never_reports_a_run_working_again_as_settled(self):
        from bench_router import coordination as co
        for resume, ok_polls in ((True, 0), (False, 1)):  # False: a person woke the agent on the board itself
            with self.subTest(resume=resume):
                fake = FakeProjects(after_status="idle")
                out = self.run_(fake, self.task(task_id=f"t{ok_polls}"))
                self.assertEqual(out["status"], "result_invalid")
                if resume:
                    hd.resume_run(self.cwd, out["run_id"], runner=fake)
                    self.assertEqual((self.receipt(out)["status"], co.inspect()["active"]), ("timed_out", 1))
                fake.status, shows = "working", []
                def flaky(cmd, **kw):
                    if cmd[:2] == [hd.PROJECTS_BIN, "show"]:
                        shows.append(1)
                        if len(shows) > ok_polls:
                            return subprocess.CompletedProcess(cmd, 1, "", "board unavailable")
                    return fake(cmd, **kw)
                got = hd.collect_run(self.cwd, out["run_id"], 60000, runner=flaky)
                self.assertEqual((got["status"], co.inspect()["active"]), ("delivery_uncertain", 1))
                fake.status = "idle"
                self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "result_invalid")

    def test_v281_release_of_a_finished_tui_run_settles_from_its_exit_code(self):
        from bench_router import coordination as co
        self.enterContext(patch.object(hd, "time", time))
        writer = (f"import os, sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); from test_p2 import write_result; "
                  "from types import SimpleNamespace; write_result()(SimpleNamespace(worktree_of=lambda _: os.getcwd()), sys.argv[1])")
        fake = FakeTui()
        with patch.object(hd, "headless_argv", return_value=[sys.executable, "-c", writer]):
            out = self.run_(fake, self.task(execution="headless"), backend=hd.TUI_BACKEND, wait_ms=0)
        code = Path(self.receipt(out)["run_dir"]) / "exit_code"
        for _ in range(100):
            if code.exists():
                break
            time.sleep(0.1)
        fake.socket = "/home/u/.config/herdr/sessions/other/herdr.sock"  # its herdr server is gone
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "delivery_uncertain")
        co.resolve(out["coordination_key"], "worker stopped; effects inspected")
        rc = self.receipt(out)
        self.assertEqual((rc["status"], rc["task_outcome"], co.inspect()["active"]), ("completed", "success", 0))

    def test_v252_acp_fork_starts_from_the_source_branch_and_session(self):
        from bench_router import acp
        log = self._acp()
        src = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        fork = (self.cwd, src["run_id"])
        with self.assertRaisesRegex(r.InputError, "fork: not supported"):  # the source is still live
            self.run_(FakeProjects(), self.task(task_id="f1"), backend=hd.ACP_BACKEND, wait_ms=0, fork=fork)
        self.assertEqual(self._settle(src)["status"], "blocked")
        self.assertEqual(self._answer(src, "yes")["status"], "completed")
        wt = self.receipt(src)["worktree"]
        Path(wt, "explored.txt").write_text("found\n")
        for cmd in (["add", "explored.txt"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", wt, *cmd], check=True)
        with self.assertRaisesRegex(r.InputError, "needs --runner acp"):
            self.run_(FakeProjects(), self.task(task_id="f1"), backend=hd.LOCAL_BACKEND, fork=fork)
        with self.assertRaisesRegex(r.InputError, "source run's profile a"):
            hd.dispatch(self.task(task_id="f1"), self.cfg, MAPPING, None, [], profile_id="b", backend=hd.ACP_BACKEND, fork=fork)
        out = self.run_(FakeProjects(), self.task(task_id="f1", prompt="try variant one"), backend=hd.ACP_BACKEND,
                        wait_ms=0, fork=fork)
        self.assertEqual(self._settle(out)["status"], "blocked")
        res = self._answer(out, "yes")
        self.assertEqual((res["status"], res["task_outcome"]), ("completed", "success"), res["last_observation"])
        rc = self.receipt(res)
        self.assertEqual(Path(rc["worktree"], "explored.txt").read_text(), "found\n")  # the source's work
        self.assertEqual((rc["acp_fork"]["run_id"], "fork" in rc["acp_spec"]), (src["run_id"], False))
        self.assertEqual(json.loads((Path(rc["run_dir"]) / "acp.json").read_text())["session_id"], "fork-s1")
        with patch.object(acp, "RESUME_IDLE_S", 0.3):  # the fork's resume reopens the fork's own session
            hd.resume_run(self.cwd, out["run_id"])
        self.assertEqual(self._settle(out)["status"], "completed")
        calls = [json.loads(x) for x in log.read_text("utf-8").splitlines()]
        self.assertEqual(([c["fork"] for c in calls if "fork" in c], [c["resume"] for c in calls if "resume" in c]),
                         (["s1"], ["fork-s1"]))
        self.assertEqual([c["prompt"][:15] for c in calls if "prompt" in c][1], "try variant one")
        self.assertEqual([c["config"] for c in calls if "config" in c][2:], [["model", "m"], ["effort", "high"]] * 2)

    def test_v249_acp_headless_run_never_asks(self):
        log = self._acp()
        res = self._settle(self.run_(FakeProjects(), self.task(execution="headless"), backend=hd.ACP_BACKEND, wait_ms=0))
        self.assertEqual((res["status"], res["capabilities"]), ("completed", []), res["last_observation"])
        calls = [json.loads(x) for x in log.read_text("utf-8").splitlines()]
        self.assertEqual(calls[0]["argv"], ["--never-ask"])
        self.assertEqual([c["config"] for c in calls if "config" in c], [["model", "m"], ["effort", "high"], ["mode", "full"]])
        self.assertEqual([c["permission"]["optionId"] for c in calls if "permission" in c], ["yes"])
        with self.assertRaisesRegex(r.InputError, "answer: not supported by this headless"):
            hd.answer_run(self.cwd, res["run_id"], "yes")

    def test_v247_acp_refused_model_fails_before_any_prompt(self):
        log = self._acp(refuse="m")
        res = self._settle(self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0))
        self.assertEqual((res["status"], self.receipt(res)["exit_code"]), ("execution_failed", "1"))
        self.assertNotIn('"prompt"', log.read_text("utf-8"))
        self.assertIn("[acp] failed: session/set_config_option: unknown value m", (Path(self.receipt(res)["run_dir"]) / "output.log").read_text("utf-8"))
        from bench_router import acp
        self.assertEqual(acp.probe({"kind": "agy"}, lambda _: None), "acp_launcher_not_found")
        self.assertEqual(acp.probe({"kind": "custom"}, which), "acp_agent_unsupported")
        self.assertIsNone(acp.probe({"kind": "codex"}, which))

    def test_v248_acp_stop_ends_host_and_agent(self):
        gate = Path(self.tmp.name) / "never"
        self._acp(gate=str(gate))
        out = self.run_(FakeProjects(), backend=hd.ACP_BACKEND, wait_ms=0)
        self.assertEqual(hd.stop_run(self.cwd, out["run_id"])["status"], "stop_sent")
        res = self._settle(out)
        self.assertEqual((res["status"], self.receipt(res)["process_exited"]), ("execution_failed", True))


class P2Availability(unittest.TestCase):
    def test_agy_native_model_list_precedes_codexbar_quota(self):
        def runner(cmd, **kw):
            if cmd[:2] == ["agy", "models"]:
                return SimpleNamespace(returncode=0, stdout="gemini-4-argon-high\tGemini 4 Argon (High)\n", stderr="")
            return SimpleNamespace(returncode=0, stdout=json.dumps([{"provider": "antigravity", "source": "cli", "usage": {"updatedAt": hd._iso(hd._now()), "primary": {"usedPercent": 10}}}]), stderr="")
        profiles = [profile("ok", kind="agy", executable="agy", args=["--model", "gemini-4-argon-high"]),
                    profile("missing", kind="agy", executable="agy", args=["--model", "gone-high"])]
        with patch.object(hd.shutil, "which", return_value="/usr/bin/tool"):
            got = hd.probe_profiles(profiles, which=lambda _: "/usr/bin/tool", runner=runner)
        self.assertEqual(got, {"ok": None, "missing": "agy_model_unavailable"})


if __name__ == "__main__":
    unittest.main()
