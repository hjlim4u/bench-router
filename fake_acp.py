"""Fake ACP agent for test_p2: answers setup, asks one permission per turn, writes the router result on turn 1.

FAKE_ACP_LOG: JSON lines of what it was asked. FAKE_ACP_GATE: turn 1 waits until this file exists.
FAKE_ACP_REFUSE: a config value it rejects. A session/cancel ends the turn with stopReason cancelled.
session/resume reopens the session it names; session/fork answers fork-<id>. Turns count again from 1 in each process.
"""
import json
import os
import select
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
from test_p2 import write_result  # noqa: E402

log = Path(os.environ["FAKE_ACP_LOG"])
buf, cancelled = b"", False


def note(**kw):
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(kw) + "\n")


def send(msg):
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def read(timeout=None):
    """The next client message, or None at EOF or after timeout. Records a session/cancel and reads past it."""
    global buf, cancelled
    while True:
        while b"\n" not in buf:  # own buffer on fd 0, so select sees what is not read yet
            if timeout is not None and not select.select([0], [], [], timeout)[0]:
                return None
            chunk = os.read(0, 65536)
            if not chunk:
                return None
            buf += chunk
        line, buf = buf.split(b"\n", 1)
        m = json.loads(line)
        if m.get("method") != "session/cancel":
            return m
        note(cancel=turns)
        cancelled = True
        if timeout is not None:
            return None


note(argv=sys.argv[1:])
cwd, turns = None, 0
while (m := read()) is not None:
    i, p = m.get("id"), m.get("params") or {}
    if m["method"] == "initialize":
        send({"jsonrpc": "2.0", "id": i, "result": {"protocolVersion": 1, "agentCapabilities": {
            "sessionCapabilities": {"resume": {}, "fork": {}}}}})
    elif m["method"] in ("session/new", "session/resume", "session/fork"):
        cwd = p["cwd"]
        if m["method"] != "session/new":
            note(**{m["method"][8:]: p["sessionId"]})
        sid = f"fork-{p['sessionId']}" if m["method"] == "session/fork" else "s1"
        send({"jsonrpc": "2.0", "id": i, "result": {"sessionId": sid, "configOptions": [
            {"id": "model", "category": "model"}, {"id": "effort", "category": "thought_level"},
            {"id": "mode", "category": "mode"}]}})
    elif m["method"] == "session/set_config_option":
        note(config=[p["configId"], p["value"]])
        if p["value"] == os.environ.get("FAKE_ACP_REFUSE"):
            send({"jsonrpc": "2.0", "id": i, "error": {"code": -32602, "message": f"unknown value {p['value']}"}})
        else:
            send({"jsonrpc": "2.0", "id": i, "result": {}})
    elif m["method"] == "session/prompt":
        turns, cancelled = turns + 1, False
        text = p["prompt"][0]["text"]
        note(prompt=text[:40])
        send({"jsonrpc": "2.0", "id": f"perm{turns}", "method": "session/request_permission", "params": {
            "sessionId": "s1", "toolCall": {"toolCallId": "t", "title": f"write result {turns}"},
            "options": [{"optionId": "no", "kind": "reject_once", "name": "No"},
                        {"optionId": "yes", "kind": "allow_once", "name": "Yes"}]}})
        note(permission=read()["result"]["outcome"])
        gate = os.environ.get("FAKE_ACP_GATE")
        while turns == 1 and gate and not os.path.exists(gate) and not cancelled:
            read(0.05)
        if cancelled:
            send({"jsonrpc": "2.0", "id": i, "result": {"stopReason": "cancelled"}})
            continue
        if turns == 1 and "결과 디렉터리" in text:  # a resumed process starts with a follow-up message, not the task
            write_result()(SimpleNamespace(worktree_of=lambda _: cwd), text)
        send({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": "s1", "update": {
            "sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": f"turn {turns} done"}}}})
        send({"jsonrpc": "2.0", "id": i, "result": {"stopReason": "end_turn"}})
