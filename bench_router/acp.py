"""ACP runner: a detached host process holds one Agent Client Protocol session for a run.

The router starts `python -m bench_router.acp` like the local runner's one-shot CLI: same router worktree, process
group, output.log and exit_code, so collect and stop reuse the local paths. The host starts the profile's ACP agent
on stdio, opens a session in the worktree, applies the profile's model and effort as session config options, sends
input.txt, then every message `tell` queued meanwhile as a further turn of the same session, and exits. Headless runs
never ask and any permission request is answered allow_once, as in the local runner. Interactive runs keep the user's
permission settings, as on herdr-tui: a permission request waits in acp_pending.json (the run collects as `blocked`)
until `answer` writes acp_answer.json. `cancel` names the running turn (acp_turn) in acp_cancel: the host sends
session/cancel, answers a waiting permission request `cancelled`, and goes on with the next queued message, if any.
Other client requests are refused. `resume` starts a new host on a settled run: it resumes the recorded session
(session/resume) and sends the messages `tell` queues, waiting RESUME_IDLE_S for the first one. A run dispatched
with a fork source starts from that run's branch and forks its session (session/fork) instead of opening a new one.

Measured agents, options and modes: docs/evidence/2026-12-14-acp-capability-probe.md.
"""
import contextlib
import hashlib
import json
import os
import queue
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from . import locking
from . import routing as r

# kind -> (ACP stdio server argv, extra args of a headless run, session mode of a headless run, of an interactive run).
# Headless runs never ask. Interactive runs keep the user's settings, except Codex: its sandbox cannot commit in a git
# worktree (as on herdr-tui). Adapters run at their latest release, which may be newer than the measured one; OVERRIDES pins one.
AGENTS = {
    "agy": (["agy", "acp"], ["--dangerously-skip-permissions"], None, None),
    "claude": (["npx", "-y", "@agentclientprotocol/claude-agent-acp@latest"], [], "bypassPermissions", None),
    "codex": (["npx", "-y", "@agentclientprotocol/codex-acp@latest"], [], "agent-full-access", "agent-full-access"),
}
OVERRIDES = {"claude": "BENCH_ROUTER_ACP_CLAUDE", "codex": "BENCH_ROUTER_ACP_CODEX"}  # a whole command line: another version or binary
SETUP_S = 180  # initialize/session/config calls; the first npx run downloads the adapter
RESUME_IDLE_S = 300  # a resumed session waits this long for its first `tell`, then closes again
QUEUE, CLOSED, LOCK = "acp_queue", "acp_closed", "acp.lock"
PENDING, ANSWER, CANCEL, TURN = "acp_pending.json", "acp_answer.json", "acp_cancel", "acp_turn"


class AcpError(Exception):
    pass


def command(kind):
    """The agent's argv: the kind's OVERRIDES variable replaces the default command when it is not blank."""
    var = OVERRIDES.get(kind)
    try:
        argv = shlex.split(r.host_setting(var)) if var else []
    except ValueError as e:
        raise r.InputError(f"{var}: {e}")
    return argv or AGENTS[kind][0]


def probe(p, which):
    """Reason the ACP runner cannot run this profile, or None."""
    if p.get("kind") not in AGENTS:
        return "acp_agent_unsupported"
    return None if which(command(p["kind"])[0]) else "acp_launcher_not_found"


def spec(rc, profile, model, effort):
    """What the host runs, resolved here so the host reads no tables; kept in the receipt for `resume`."""
    _, headless_args, headless_mode, interactive_mode = AGENTS[profile["kind"]]
    agent = command(profile["kind"])
    ask = rc.get("execution") != "headless"
    return {"agent": agent + ([] if ask else headless_args), "model": model, "effort": effort,
            "mode": interactive_mode if ask else headless_mode, "ask": ask}


def host(rc, spec):
    """(argv, env) of the host process; env makes this package importable from the worktree."""
    root = str(Path(__file__).resolve().parent.parent)
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, (root, os.environ.get("PYTHONPATH"))))}
    return [sys.executable, "-m", "bench_router.acp", rc["run_dir"], rc["worktree"], json.dumps(spec)], env


def tell(rc, text):
    """Queue one message as the session's next turn. Refused once the host has taken its last turn."""
    from . import herdr as h
    rd, digest = Path(rc["run_dir"]), hashlib.sha256(text.encode("utf-8")).hexdigest()
    with locking.exclusive(rd / LOCK, r.InputError("ACP message queue is busy; retry"), wait_s=5):
        if (rd / CLOSED).exists():  # the host took its last turn before the receipt shows it settled
            raise r.InputError("the run's ACP session has ended; `resume` it or dispatch a new round")
        (rd / QUEUE).mkdir(exist_ok=True)
        r.atomic_write(rd / QUEUE / f"{time.time_ns():020d}.txt", text.encode("utf-8"))
        log = h._log_event(rc, {"sha256": digest, "state": "queued", "bytes": len(text.encode("utf-8")), "text": text})
    return {"schema_version": r.SCHEMA_VERSION, "status": "queued", "run_id": rc["run_id"], "thread_id": None,
            "sha256": digest, "messages_path": str(log)}


def pending(rc):
    """The permission request an interactive run waits on, or None once answered (the host takes up to 0.2 s to see it)."""
    rd = Path(rc["run_dir"])
    try:
        req = json.loads((rd / PENDING).read_text("utf-8"))
    except (OSError, ValueError):
        return None
    try:
        if json.loads((rd / ANSWER).read_text("utf-8")).get("request_id") == req.get("request_id"):
            return None
    except (OSError, ValueError):
        pass
    try:  # its turn is being cancelled: the host answers it `cancelled`
        if (rd / CANCEL).read_text("utf-8") == (rd / TURN).read_text("utf-8"):
            return None
    except OSError:
        pass
    return req


def answer(rc, option_id):
    """Answer the waiting permission request with one of its options. Logged; the host replies to the agent."""
    from . import herdr as h
    req = pending(rc)  # herdr._require already refused a settled run
    if req is None:
        raise r.InputError("no permission request is waiting; collect the run")
    ids = [o["optionId"] for o in req["options"]]
    if option_id not in ids:
        raise r.InputError(f"--option must be one of {ids}")
    r.atomic_write(Path(rc["run_dir"]) / ANSWER,
                   json.dumps({"request_id": req["request_id"], "option_id": option_id}).encode("utf-8"))
    log = h._log_event(rc, {"state": "answered", "request": req["title"], "option_id": option_id})
    return {"schema_version": r.SCHEMA_VERSION, "status": "sent", "run_id": rc["run_id"], "request": req["title"],
            "option_id": option_id, "messages_path": str(log)}


def cancel(rc):
    """Cancel the running turn; the session stays open for the next queued message. Ends the run when none is queued."""
    from . import herdr as h
    rd = Path(rc["run_dir"])
    try:
        turn = int((rd / TURN).read_text("utf-8"))
    except (OSError, ValueError):
        turn = None
    if turn is None:
        raise r.InputError("no turn is running; collect the run")
    r.atomic_write(rd / CANCEL, str(turn).encode("utf-8"))  # a turn that ends first is not cancelled
    queued = len(list((rd / QUEUE).glob("[0-9]*.txt"))) if (rd / QUEUE).exists() else 0
    log = h._log_event(rc, {"state": "cancel_requested", "turn": turn, "queued": queued})
    return {"schema_version": r.SCHEMA_VERSION, "status": "sent", "run_id": rc["run_id"], "turn": turn,
            "queued": queued, "messages_path": str(log)}


def _wait_answer(rd, m, title, options, cancelled):
    """Publish the request, then block until `answer` names one of its options (None once the turn is cancelled)."""
    r.atomic_write(rd / PENDING, json.dumps({"request_id": m["id"], "title": title, "options": [
        {k: o.get(k) for k in ("optionId", "kind", "name")} for o in options]}).encode("utf-8"))
    print(f"\n[acp] waiting for `answer`: {title}", flush=True)
    choice = None
    while True:
        try:
            a = json.loads((rd / ANSWER).read_text("utf-8"))
            if a.get("request_id") == m["id"]:
                choice = a["option_id"]
                break
        except (OSError, ValueError):
            pass
        if cancelled():
            break
        time.sleep(0.2)
    (rd / PENDING).unlink()
    (rd / ANSWER).unlink(missing_ok=True)
    return choice


def _queue_lock(rd):
    return locking.exclusive(rd / LOCK, AcpError("ACP message queue is busy"), wait_s=30)


def _next_message(rd, wait_s=0):
    """The oldest queued message, waiting up to wait_s for one; None after marking the session closed to new messages."""
    from . import herdr as h
    end = time.monotonic() + wait_s
    while True:
        with _queue_lock(rd):
            files = sorted((rd / QUEUE).glob("[0-9]*.txt")) if (rd / QUEUE).exists() else []
            if files:
                text = files[0].read_text("utf-8")
                files[0].unlink()
                break
            if time.monotonic() >= end:
                (rd / CLOSED).touch()
                return None
        time.sleep(0.5)
    h._log_event({"run_dir": str(rd)}, {"sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "state": "delivered"})
    return text


def _reply(m, ask_dir=None, cancelled=lambda: False):
    """Reply to an agent request: permission from `answer` (ask_dir set) or allow_once; anything else refused."""
    if m["method"] == "session/request_permission":
        opts = m["params"].get("options") or []
        title = (m["params"].get("toolCall") or {}).get("title")
        if ask_dir:
            choice = _wait_answer(ask_dir, m, title, opts, cancelled)
        else:
            pick = next((o for o in opts if o.get("kind") == "allow_once"),
                        next((o for o in opts if str(o.get("kind", "")).startswith("allow")), None))
            choice = pick and pick["optionId"]
        print(f"\n[acp] permission {choice or 'cancelled'}: {title}", flush=True)
        outcome = {"outcome": "selected", "optionId": choice} if choice else {"outcome": "cancelled"}
        return {"jsonrpc": "2.0", "id": m["id"], "result": {"outcome": outcome}}
    return {"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": f"{m['method']} not offered"}}


def _show(update):
    kind = update.get("sessionUpdate")
    if kind == "agent_message_chunk" and (update.get("content") or {}).get("type") == "text":
        print(update["content"]["text"], end="", flush=True)
    elif kind == "tool_call":
        print(f"\n[acp] tool: {update.get('title')}", flush=True)


class Rpc:
    """JSON-RPC client over the agent's stdio; agent requests are answered while a call waits."""

    def __init__(self, argv, cwd, stderr, run_dir, ask):
        self.rd, self.ask = Path(run_dir), ask
        self.sid = self.turn = None  # turn: the running session/prompt, which `cancel` may name
        self.cancel_sent = False
        self.p = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr,
                                  text=True, encoding="utf-8", errors="replace")
        self.lines, self.n = queue.Queue(), 0
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            for line in self.p.stdout:
                self.lines.put(line)
        finally:
            self.lines.put(None)  # call() reads this as "agent exited", whatever ended the reading

    def _send(self, msg):
        try:
            self.p.stdin.write(json.dumps(msg) + "\n")
            self.p.stdin.flush()
        except OSError as e:
            with contextlib.suppress(OSError):
                self.p.stdin.close()  # drop the unsent text, or Python retries it at exit
            raise AcpError(f"agent exited (its input is closed: {e})") from e

    def cancelled(self):
        """True once `cancel` named the running turn; sends session/cancel the first time."""
        if self.turn is None:
            return False
        if not self.cancel_sent:
            try:
                if (self.rd / CANCEL).read_text("utf-8") != str(self.turn):
                    return False
            except OSError:
                return False
            self._send({"jsonrpc": "2.0", "method": "session/cancel", "params": {"sessionId": self.sid}})
            self.cancel_sent = True
            print("\n[acp] cancel sent", flush=True)
        return True

    def call(self, method, params, timeout=None):
        self.n += 1
        self._send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        end = None if timeout is None else time.monotonic() + timeout
        while True:
            self.cancelled()
            try:
                line = self.lines.get(timeout=0.2 if end is None else min(0.2, max(0, end - time.monotonic())))
            except queue.Empty:
                if end is not None and time.monotonic() >= end:
                    raise AcpError(f"{method}: no answer within {timeout}s") from None
                continue
            if line is None:
                raise AcpError(f"{method}: agent exited ({self.p.wait()})")
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if not isinstance(m, dict):
                continue
            if "method" in m:
                if "id" in m:  # a permission wait also ends when the agent is gone: nobody is left to answer
                    self._send(_reply(m, self.rd if self.ask else None,
                                      lambda: self.cancelled() or self.p.poll() is not None))
                elif m["method"] == "session/update":
                    _show(m["params"].get("update") or {})
            elif m.get("id") == self.n:
                if "error" in m:
                    error = m["error"] or {}
                    data = error.get("data")  # adapters put the reason here behind a bare "Internal error"
                    detail = data.get("details") if isinstance(data, dict) else None
                    raise AcpError(f"{method}: {error.get('message')}" + (f" ({detail})" if detail else ""))
                return m.get("result") or {}

    def close(self):
        self.p.terminate()
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.kill()


def _initialize(agent):
    return agent.call("initialize", {"protocolVersion": 1, "clientCapabilities": {},
                                     "clientInfo": {"name": "bench-router", "version": "1"}}, SETUP_S)


def _configure(agent, sid, options, spec):
    """Set the spec's model, effort and mode as session config options; returns the options as they then are."""
    for category, value in (("model", spec["model"]), ("thought_level", spec["effort"]), ("mode", spec["mode"])):
        oid = next((o["id"] for o in options if o.get("category") == category), None)
        if value and not oid:
            raise AcpError(f"agent offers no {category} option for {value!r}; nothing sent")
        if value:  # an agent may map the value (claude-opus-5-5 -> opus); a refused value is an error
            options = agent.call("session/set_config_option",
                                 {"sessionId": sid, "configId": oid, "value": value}, SETUP_S).get("configOptions", options)
    return options


def check(profiles, model_effort, which=shutil.which):
    """Apply what a headless run would set for every enabled profile of each ACP kind, without sending a prompt:
    one agent per kind, one session per model. Returns one entry per kind."""
    kinds = {}
    for p in profiles:
        if p.get("enabled", True) and p.get("kind") in AGENTS:
            kinds.setdefault(p["kind"], []).append(p)
    return [_check_kind(kind, rows, model_effort, which) for kind, rows in kinds.items()]


def _check_kind(kind, profiles, model_effort, which):
    base = spec({"execution": "headless"}, {"kind": kind}, None, None)
    out = {"kind": kind, "command": command(kind), "agent_version": None, "checked": len(profiles), "accepted": 0,
           "failed": []}
    models = {}
    for p in profiles:
        me = model_effort(p)
        if me is None:
            out["failed"].append({"profile": p["id"], "error": "args beyond model/effort"})
        else:
            models.setdefault(me[0], []).append((p["id"], me[1]))
    if which(out["command"][0]) is None:
        return {**out, "error": "acp_launcher_not_found"}
    with tempfile.TemporaryDirectory() as d, open(Path(d) / "agent.stderr.log", "w+b") as err:
        agent = None
        try:
            agent = Rpc(base["agent"], d, err, d, False)
            out["agent_version"] = (_initialize(agent).get("agentInfo") or {}).get("version")
            for model, rows in models.items():
                new = agent.call("session/new", {"cwd": d, "mcpServers": []}, SETUP_S)
                options = new.get("configOptions") or []
                for profile_id, effort in rows:
                    try:
                        options = _configure(agent, new["sessionId"], options, {**base, "model": model, "effort": effort})
                        out["accepted"] += 1
                    except AcpError as e:
                        out["failed"].append({"profile": profile_id, "model": model, "effort": effort, "error": str(e)})
        except (AcpError, OSError) as e:  # the agent did not start or open a session
            err.seek(0)
            out["error"] = f"{e}; stderr: {err.read()[-500:].decode('utf-8', 'replace').strip()}"
        finally:
            if agent:
                agent.close()
    return out


def _open(agent, cwd, spec):
    """A new session; the recorded one when spec names it to resume; a copy of another run's when it names one to
    fork (the copy works in this run's cwd). Returns (session id, config options)."""
    init = _initialize(agent)
    method = next((m for m in ("resume", "fork") if spec.get(m)), None)
    if method is None:
        new = agent.call("session/new", {"cwd": cwd, "mcpServers": []}, SETUP_S)
        return new["sessionId"], new.get("configOptions") or []
    if ((init.get("agentCapabilities") or {}).get("sessionCapabilities") or {}).get(method) is None:
        raise AcpError(f"agent offers no session/{method}; dispatch a new round")
    source = spec[method]
    res = agent.call(f"session/{method}", {"sessionId": source, "cwd": cwd, "mcpServers": []}, SETUP_S)
    sid = source if method == "resume" else res.get("sessionId")
    if not sid:  # never fall back to the source: its turns would land in the other run's session
        raise AcpError("session/fork returned no sessionId")
    print(f"\n[acp] {method.rstrip('e')}ed session {source}" + (f" -> {sid}" if sid != source else ""), flush=True)
    return sid, res.get("configOptions") or []


def fork_source(cwd, run_id):
    """What a new run needs to fork a settled acp run's session: its session, branch and profile."""
    from . import herdr as h
    src = h.load_receipt(os.path.realpath(cwd), run_id)
    h._require(src, "fork")  # a settled interactive acp run; `route --fork-from` names it
    try:
        sid = json.loads((Path(src["run_dir"]) / "acp.json").read_text("utf-8"))["session_id"]
    except (OSError, ValueError, KeyError):
        sid = None
    if not sid or not src.get("acp_spec") or not src.get("branch"):
        raise r.InputError("--fork-from: no ACP session recorded for that run")
    return {"cwd": src["cwd"], "run_id": run_id, "session_id": sid, "branch": src["branch"], "profile": src["profile"]}


def run(run_dir, cwd, spec):
    """One session: the task prompt (or, resumed, the first queued message), then queued messages.
    Returns the exit code the router settles on: 2 when the last turn did not end normally."""
    rd = Path(run_dir)
    resume = spec.get("resume")
    with open(rd / "agent.stderr.log", "ab") as err:
        agent = Rpc(spec["agent"], cwd, err, rd, spec["ask"])
        try:
            sid, options = _open(agent, cwd, spec)
            agent.sid = sid
            if options or not (resume or spec.get("fork")):  # else the agent kept the settings and lists none
                options = _configure(agent, sid, options, spec)
            r.atomic_write(rd / "acp.json", json.dumps({"session_id": sid, "config": {
                o["id"]: o.get("currentValue") for o in options}}).encode("utf-8"))
            text = _next_message(rd, spec.get("idle_s", RESUME_IDLE_S)) if resume else (rd / "input.txt").read_text("utf-8")
            stop, turn = None, 0
            while text is not None:
                turn += 1
                r.atomic_write(rd / TURN, str(turn).encode("utf-8"))
                agent.turn, agent.cancel_sent = turn, False
                stop = agent.call("session/prompt", {"sessionId": sid, "prompt": [{"type": "text", "text": text}]}).get("stopReason")
                agent.turn = None
                (rd / TURN).unlink()
                print(f"\n[acp] turn ended: {stop}", flush=True)
                text = _next_message(rd)
            return 0 if stop in (None, "end_turn") else 2  # None: a resumed session that got no message
        finally:
            agent.close()


def main(argv):
    run_dir, cwd, spec = argv
    rd, code = Path(run_dir), 1
    try:
        code = run(run_dir, cwd, json.loads(spec))
    except Exception as e:  # the router reads the reason from output.log and settles on the exit code
        print(f"\n[acp] failed: {e}", flush=True)
        if (rd / TURN).exists():  # a turn was running; otherwise 1: nothing touched an earlier turn's result
            code = 2
    finally:
        with _queue_lock(rd):  # after a failure, refuse further tell; queued messages stay undelivered
            (rd / CLOSED).touch()
        r.atomic_write(rd / "exit_code", f"{code}\n".encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
