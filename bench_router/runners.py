"""Herdr-free execution behind the same receipts, admission and result contract as herdr.py.

local: the profile's one-shot CLI runs as a detached local subprocess in a router git worktree.
acp: as local, but the subprocess is the ACP host (acp.py), which keeps one agent session open for `tell`.
herdr-tui: the same one-shot CLI, typed into the root pane of its own herdr TUI workspace (herdr CLI only, no
plugin), so a human can watch it; the workspace is closed once the run settles.
external: the router prepares worktree, prompt and receipt, returns an `invocation`, and the caller runs the
agent however its environment allows (API, host Agent tool, remote job); `collect` then checks the result files.
"""
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
from datetime import timedelta
from pathlib import Path

from . import herdr as h
from . import routing as r


def _prepare(rc, prompt):
    """Router worktree from HEAD + input.txt. Nothing has been started yet, so a failure settles as not attempted."""
    wt, branch = h.run_worktree(rc), f"br/{rc['run_id']}"
    from . import parallel  # a fork starts from its source run's work
    parallel._git(h.repo_cwd(rc), "worktree", "add", "-b", branch, str(wt), (rc.get("acp_fork") or {}).get("branch", "HEAD"))
    rc.update(worktree=str(wt), branch=branch)
    r.atomic_write(Path(rc["run_dir"]) / "input.txt", prompt.encode("utf-8"))
    (wt / h.RESULT_REL / rc["run_id"]).mkdir(parents=True, exist_ok=True)


def _fail(rc, note):
    rc["status"] = "execution_failed"
    h._observe(rc, note=note)
    h.save(rc)
    return rc


def _herdr(argv, runner, raw=False, timeout_s=h.SHORT_CALL_S):
    return h.project_call(argv, runner, raw=raw, timeout_s=timeout_s, exe=h.TUI_BIN)


def _wait_args(wait_s):
    """A herdr-side wait within collect's budget, instead of collect polling each second; None when no budget."""
    return (["--timeout", str(int(wait_s * 1000))], wait_s + h.SHORT_CALL_S) if wait_s >= 1 else None


def _end_marker(rc):
    return f"bench-router-exited-{rc['run_id']}"


HERDR_MIN = (0, 9, 2)  # completion_seq is first documented in 0.9.2; without it interactive runs never settle


def _status(runner):
    """`herdr status server` as {field: value}; it has no JSON form."""
    out, _ = _herdr(["status", "server"], runner, raw=True)
    return dict(line.split(": ", 1) for line in (out or "").splitlines() if ": " in line)


def _socket(runner):
    """The herdr server this call reaches; workspace and pane ids are only unique within one server."""
    return _status(runner).get("socket")


def _same_server(rc, runner):
    if _socket(runner) != rc["herdr_socket"]:
        raise r.InputError(f"herdr-tui: this shell reaches another herdr server than the run's ({rc['herdr_socket']}); "
                           "collect or stop it from that herdr session")


def _start_tui(rc, argv, runner, wait_ms, chat=None):
    status = _status(runner)
    rc["herdr_socket"] = status.get("socket")
    if not rc["herdr_socket"]:
        return _fail(rc, "herdr-tui: no running herdr server (herdr status server); nothing started")
    m = re.match(r"(\d+)\.(\d+)\.(\d+)", status.get("version", ""))
    if not m or tuple(map(int, m.groups())) < HERDR_MIN:
        return _fail(rc, f"herdr-tui: herdr {status.get('version', '?')} is older than "
                         f"{'.'.join(map(str, HERDR_MIN))}; run herdr update; nothing started")
    obj, err = _herdr(["workspace", "create", "--cwd", rc["worktree"], "--no-focus",
                       "--label", f"bench-router {rc['task_id']} r{rc['round']}"], runner)
    try:
        res = obj["result"]
        # the terminal id changes when herdr restarts and restores the pane as a new shell
        rc.update(workspace_id=res["workspace"]["workspace_id"], pane_id=res["root_pane"]["pane_id"],
                  herdr_terminal=res["root_pane"]["terminal_id"])
    except (KeyError, TypeError):
        return _fail(rc, f"herdr-tui: workspace create failed ({(err or {}).get('message')}); nothing started")
    if chat:
        h.save(rc)
        return _start_agent(rc, *chat, runner, wait_ms)
    rc["delivery_state"] = "submission_attempted"
    h.save(rc)  # Persist before typing the command: a lost response must never start a second CLI.
    rd = Path(rc["run_dir"])
    q = lambda name: shlex.quote(str(rd / name))
    # stdin from /dev/null as in local; exit_code appears only after tee ends, so closing on it loses no output
    command = (f"{shlex.join(['sh', '-c', h.headless_script(rc, argv, publish=False)])} </dev/null 2>&1 "
               f"| tee {q('output.log')}; mv {q('exit_code.tmp')} {q('exit_code')}; "
               f"printf 'bench-router-%s-%s\\n' exited {rc['run_id']}")  # the end marker pane wait-output waits for
    _, err = _herdr(["pane", "run", rc["pane_id"], command], runner, raw=True)  # pane run prints nothing on success
    if err:
        rc.update(status="delivery_uncertain", delivery_state="uncertain")
        h._observe(rc, error=err, note="herdr-tui: pane run unconfirmed; inspect the pane, never rerun")
        h.save(rc)
        return rc
    return h.collect(rc, h._wait(rc, wait_ms), runner=runner)


def _screen_tail(rc, runner):
    out, _ = _herdr(["agent", "read", rc["agent_name"]], runner, raw=True)
    return (out or "").strip()[-400:]


def _start_agent(rc, profile, prompt, runner, wait_ms):
    """Interactive: start the profile's agent in the workspace pane, then submit the prompt once."""
    rc["agent_name"] = "br-" + rc["run_id"][:12]
    h.save(rc)
    _, err = _herdr(["agent", "start", rc["agent_name"], "--kind", profile["kind"], "--pane", rc["pane_id"],
                     "--timeout", "60000", "--", *profile["args"]], runner)
    if err:  # nothing was sent yet, so failing is safe; e.g. the folder-trust question blocks a new folder
        note = f"herdr-tui: agent did not start ({err['message']}); screen: {_screen_tail(rc, runner)!r}; nothing sent"
        _herdr(["workspace", "close", rc["workspace_id"]], runner)
        return _fail(rc, note)
    rc["delivery_state"] = "submission_attempted"
    h.save(rc)  # Persist before the prompt: a lost response must never submit it twice.
    _, err = _herdr(["agent", "prompt", rc["agent_name"], prompt, "--wait", "--until", "working", "--until", "blocked",
                     "--timeout", "20000"], runner)
    if err:
        rc.update(status="delivery_uncertain", delivery_state="uncertain")
        h._observe(rc, error=err, note="herdr-tui: prompt unconfirmed; inspect the agent, never resubmit")
        h.save(rc)
        return rc
    rc["delivery_state"] = "activity_observed"
    h.save(rc)
    return h.collect(rc, h._wait(rc, wait_ms), runner=runner)


def _replaced(rc, current, runner):
    """True, and the run failed and its workspace closed, when herdr replaced the run's terminal: a server restart
    restores the pane under the same id as a new shell, and what ran in it (CLI or agent) is gone."""
    if not rc.get("herdr_terminal") or not current or current == rc["herdr_terminal"]:
        return False
    rc.update(status="execution_failed", process_exited=True)
    h._observe(rc, note=f"herdr-tui: the pane's terminal was replaced ({rc['herdr_terminal']} -> {current}), "
                        "e.g. by a herdr server restart; what ran in it is gone")
    _release_tui(rc, runner)
    return True


def _poll_agent(rc, runner, wait_s=0):
    obj = err = None
    if wait := _wait_args(wait_s):  # herdr returns when the turn settles or asks; a timeout falls back to agent get
        obj, _ = _herdr(["agent", "wait", rc["agent_name"], "--until", "idle", "--until", "done", "--until", "blocked",
                         *wait[0]], runner, timeout_s=wait[1])
    if obj is None:
        obj, err = _herdr(["agent", "get", rc["agent_name"]], runner)
    if err:
        if "not_found" in err["message"]:  # closed by stop or a human before the turn ended with results
            rc.update(status="execution_failed", process_exited=True)
            h._observe(rc, note="herdr-tui agent is gone (stopped or closed)")
        else:
            rc["status"] = "timed_out"
            h._observe(rc, error=err, note="herdr unreachable; the agent may still be working, collect again")
        return
    agent = obj["result"]["agent"]
    if _replaced(rc, agent.get("terminal_id"), runner):
        return
    status = agent["agent_status"]
    if status == "blocked":  # a question or permission: a human answers it in herdr, then collect again
        rc.update(status="blocked", diagnostic_tail=_screen_tail(rc, runner))
        h._observe(rc, "blocked", note="herdr-tui agent waits for an answer in its pane")
    elif status in ("idle", "done") and agent.get("completion_seq") is not None:  # herdr: a turn really ended
        h.settle(rc, "done")
        if rc["status"] == "completed":
            _release_tui(rc, runner)
    else:  # working, unknown, or idle without a finished turn (the prompt may never have landed)
        rc["status"] = "timed_out"
        h._observe(rc, status, note="herdr-tui agent has not finished a turn")


def _release_tui(rc, runner):
    """Close the run's own workspace once it settled; the CLI has exited and output.log keeps its output."""
    _, err = _herdr(["workspace", "close", rc["workspace_id"]], runner)
    if err and "workspace_not_found" in err["message"]:
        err = None  # already closed (by stop or a human)
    rc["release"] = {"at": h._iso(h._now()), "workspace_id": rc["workspace_id"], **({"error": err} if err else {})}


def retry_release(rc, runner=subprocess.run):
    """A settled herdr-tui run whose workspace close failed: try again, only on the run's own herdr server.
    Returns whether the receipt changed."""
    if rc.get("backend") != h.TUI_BACKEND or not (rc.get("release") or {}).get("error"):
        return False
    if _socket(runner) != rc["herdr_socket"]:
        return False
    _release_tui(rc, runner)
    return True


def start(rc, prompt, profile, wait_ms, runner=subprocess.run):
    argv = h.headless_argv(profile) if profile.get("kind") else None
    chat = rc["backend"] == h.TUI_BACKEND and rc.get("execution") != "headless"  # a live agent in the pane
    if chat:
        prompt += ("\nherdr-tui: do not open a PR or merge; keep this worktree and branch. After writing the "
                   "results, end your turn. bench-router validates and collects the results.\n")
        if h.model_effort(profile) is None or len(prompt.encode("utf-8")) > h.MAX_PROMPT_ARG_BYTES:
            return _fail(rc, "herdr-tui: profile args beyond model/effort or a prompt over "
                             f"{h.MAX_PROMPT_ARG_BYTES} bytes; nothing started")
    elif rc["backend"] in (h.LOCAL_BACKEND, h.TUI_BACKEND) and argv is None:
        return _fail(rc, f"{rc['backend']}: no one-shot CLI for kind {profile.get('kind')!r} or args beyond model/effort")
    if rc["backend"] == h.ACP_BACKEND:
        from . import acp
        me = h.model_effort(profile) if profile.get("kind") in acp.AGENTS else None
        if me is None:
            return _fail(rc, f"acp: no ACP agent for kind {profile.get('kind')!r} or args beyond model/effort; nothing started")
    try:
        _prepare(rc, prompt)
    except (r.InputError, OSError) as e:
        return _fail(rc, f"worktree: {e}; nothing started")
    if rc["backend"] == h.EXTERNAL_BACKEND:
        rd = Path(rc["worktree"]) / h.RESULT_REL / rc["run_id"]
        rc.update(status="handed_off", delivery_state="submission_attempted", invocation={
            "cwd": rc["worktree"], "prompt_path": str(Path(rc["run_dir"]) / "input.txt"), "result_dir": str(rd),
            "argv": argv, "model_id": profile["model_id"], "deadline_at": rc["deadline_at"]})
        h._observe(rc, note="handed off: run the agent, then collect; never resend under a new task_id")
        h.save(rc)
        return rc
    if rc["backend"] == h.TUI_BACKEND:
        return _start_tui(rc, argv, runner, wait_ms, (profile, prompt) if chat else None)
    rc["delivery_state"] = "submission_attempted"
    h.save(rc)  # Persist before starting: a lost response must never start a second CLI.
    # acp: the host process speaks ACP to the agent and writes exit_code itself; the rest is the local path
    if rc["backend"] == h.ACP_BACKEND:
        rc["acp_spec"] = acp.spec(rc, profile, *me)  # without the fork: a later resume reopens this run's own session
        fork = {"fork": rc["acp_fork"]["session_id"]} if rc.get("acp_fork") else {}
        cmd, env = acp.host(rc, {**rc["acp_spec"], **fork})
    else:
        cmd, env = ["sh", "-c", h.headless_script(rc, argv)], None
    if not _launch(rc, cmd, env):
        return rc
    if rc.get("codex_notify_thread"):
        from . import codex_notify
        if not codex_notify.spawn_local_observer(rc):
            rc["monitor"] = {"error": "local observer could not start; collect the recorded run"}
            h.save(rc)
    return h.collect(rc, h._wait(rc, wait_ms))


def _launch(rc, cmd, env, append=False):
    """Start the run's process and record its pid; False, and the run failed, when it could not start."""
    try:
        with open(Path(rc["run_dir"]) / "output.log", "ab" if append else "wb") as log:
            # A new session makes the pid a process group: stop ends the shell (or host) and the agent together.
            p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                 start_new_session=True, env=env)
    except OSError as e:
        rc["process_exited"] = True
        _fail(rc, f"{rc['backend']}: could not start {cmd[0]} ({e})")
        return False
    rc["pid"] = p.pid
    h.save(rc)
    return True


def resume_acp(rc):
    """Reopen a settled acp run: admit it again, then a new host resumes the recorded session and waits for `tell`.
    The run is live again until that host exits; collect then validates the result files again."""
    from . import acp
    from . import coordination as co
    rd = Path(rc["run_dir"])
    if rc["status"] not in h.SETTLED_STATUSES:
        raise r.InputError("run is still live; `tell` it instead")
    try:
        sid = json.loads((rd / "acp.json").read_text("utf-8"))["session_id"]
    except (OSError, ValueError, KeyError):
        sid = None
    if not sid or not rc.get("acp_spec"):
        raise r.InputError("no ACP session recorded for this run; dispatch a new round")
    if not rc.get("worktree") or not Path(rc["worktree"]).is_dir():
        raise r.InputError("the run's worktree is gone; dispatch a new round")
    try:
        co.reopen(rc)
    except co.Conflict as e:
        raise r.InputError(f"resume: {e}") from e
    for name in (acp.CLOSED, acp.CANCEL, acp.TURN, acp.PENDING, acp.ANSWER, "exit_code"):
        (rd / name).unlink(missing_ok=True)
    shutil.rmtree(rd / acp.QUEUE, ignore_errors=True)  # messages the ended session never took are not sent later
    for key in ("pid", "exit_code", "exit_signal", "process_exited", "diagnostic_tail"):
        rc.pop(key, None)
    now = h._now()
    rc.update(status="timed_out", delivery_state="activity_observed", task_outcome=None, settled_contract=False,
              result_path=None, manifest_path=None, deadline_at=h._iso(now + timedelta(milliseconds=rc["timeout_ms"])),
              resumed={"at": h._iso(now), "session_id": sid})
    h._observe(rc, "working", note="ACP session resumed; waiting for `tell`")
    h._log_event(rc, {"state": "resumed", "session_id": sid})
    cmd, env = acp.host(rc, {**rc["acp_spec"], "resume": sid, "idle_s": acp.RESUME_IDLE_S})
    _launch(rc, cmd, env, append=True)
    return rc


def poll(rc, runner=subprocess.run, wait_s=0):
    """Observe once. Return True when an uncertain local observation should use the remaining wait budget."""
    if rc["status"] in h.SETTLED_STATUSES:
        if (rc["backend"] == h.LOCAL_BACKEND and rc["status"] == "execution_failed"
                and (rc.get("last_observation") or {}).get("note") == "local CLI ended without an exit code (killed or stopped)"
                and not any(e.get("state", "").startswith("stop_") for e in h._events(rc))):
            h.settle_exit(rc)  # Older receipts treated one missing process group as proof of failure.
        retry_release(rc, runner)
        return
    if rc["backend"] == h.EXTERNAL_BACKEND:
        manifest, why = h.check_result({**rc, "run_dir": str(Path(rc["worktree"]) / h.RESULT_REL / rc["run_id"])})
        if manifest:
            h.settle(rc, "done")
        else:
            rc["status"] = "handed_off"
            h._observe(rc, note=f"waiting for the caller's result ({why})")
        return
    tui = rc["backend"] == h.TUI_BACKEND
    if tui:
        _same_server(rc, runner)  # collect turns this into delivery_uncertain; nothing is closed or settled
    if tui and rc.get("agent_name"):
        return _poll_agent(rc, runner, wait_s)
    if tui and (wait := _wait_args(wait_s)) and not (Path(rc["run_dir"]) / "exit_code").exists():
        _herdr(["pane", "wait-output", rc["pane_id"], "--regex", f"^{_end_marker(rc)}$", *wait[0]], runner,
               raw=True, timeout_s=wait[1])  # returns at the end marker, or at the budget; the checks below decide
    if h.settle_exit(rc):
        if tui:
            _release_tui(rc, runner)
        return
    if tui:
        obj, err = _herdr(["pane", "get", rc["pane_id"]], runner)
        if not err and _replaced(rc, obj["result"]["pane"].get("terminal_id"), runner):
            return
        if not err:
            rc["status"] = "timed_out"
            h._observe(rc, "working", note="herdr-tui CLI still running")
        elif "pane_not_found" in err["message"]:  # closed by stop or a human before the CLI wrote its exit code
            rc.update(status="execution_failed", process_exited=True)
            h._observe(rc, note="herdr-tui pane closed without an exit code (stopped or closed)")
        else:
            rc["status"] = "timed_out"
            h._observe(rc, error=err, note="herdr unreachable; the CLI may still be running, collect again")
        return
    if not rc.get("pid"):  # The submitting process may have exited before saving the PID.
        rc["status"] = "delivery_uncertain"
        h._observe(rc, note="local PID not recorded and exit_code missing; collect this run again")
        return True
    try:
        child, status = os.waitpid(rc["pid"], os.WNOHANG)
        if child and os.WIFSIGNALED(status):
            rc["exit_signal"] = os.WTERMSIG(status)
    except ChildProcessError:
        pass  # started by another router process
    rc.pop("diagnostic_tail", None)  # an answered ACP request must not linger on the receipt
    try:
        os.killpg(rc["pid"], 0)
        from . import acp
        if rc["backend"] == h.ACP_BACKEND and (req := acp.pending(rc)):
            options = ", ".join(f"{o['optionId']} ({o['kind']})" for o in req["options"])
            rc.update(status="blocked", delivery_state="activity_observed", diagnostic_tail=f"{req['title']}: {options}")
            h._observe(rc, "blocked", note="ACP permission request waits for `answer --option`")
        else:
            rc["status"] = "timed_out"
            h._observe(rc, "working", note="local CLI still running")
    except ProcessLookupError:
        if h.settle_exit(rc):  # Publication can race the PID check.
            return
        if rc.get("exit_signal") or any(e.get("state") == "stop_sent" for e in h._events(rc)):
            rc.update(status="execution_failed", process_exited=True)
            h._observe(rc, note="local CLI stopped without an exit code")
        else:
            rc["status"] = "delivery_uncertain"
            h._observe(rc, note="local process group not visible and exit_code missing; collect this run again")
            return True
    # shortcut: pid reuse is not detected, compare /proc start time if runs outlive a reboot or last for days


def stop(rc, runner=subprocess.run):
    """local: end the process group. herdr-tui: close the run's own workspace, which ends its CLI.
    external: record the caller's word that its agent stopped. Returns an error."""
    if rc["backend"] == h.TUI_BACKEND:
        if not rc.get("workspace_id"):  # dispatch is still creating it
            return {"code": "stop_error", "message": "herdr-tui: no workspace recorded yet; stop again once dispatch returns"}
        try:
            _same_server(rc, runner)
        except r.InputError as e:
            return {"code": "herdr_server_changed", "message": str(e)[:300]}
        return _herdr(["workspace", "close", rc["workspace_id"]], runner)[1]
    if rc["backend"] == h.EXTERNAL_BACKEND:
        rc.update(status="execution_failed", process_exited=True)
        h._observe(rc, note="caller declared the external run stopped")
        h.save(rc)
        return None
    try:
        os.killpg(rc["pid"], signal.SIGTERM)
    except ProcessLookupError:
        return {"code": "stop_uncertain", "message": "local process group not visible; collect to check for exit evidence"}
    except (OSError, KeyError) as e:
        return {"code": "stop_error", "message": str(e)[:300]}
    return None
