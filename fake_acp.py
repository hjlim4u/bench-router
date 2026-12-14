"""Fake ACP agent for test_p2: answers setup, asks one permission per turn, writes the router result on turn 1.

FAKE_ACP_LOG: JSON lines of what it was asked. FAKE_ACP_GATE: turn 1 waits until this file exists.
FAKE_ACP_REFUSE: a config value it rejects.
"""
import json
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
from test_p2 import write_result  # noqa: E402

log = Path(os.environ["FAKE_ACP_LOG"])


def note(**kw):
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(kw) + "\n")


def send(msg):
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


note(argv=sys.argv[1:])
cwd, turns = None, 0
while line := sys.stdin.readline():
    m = json.loads(line)
    i, p = m.get("id"), m.get("params") or {}
    if m["method"] == "initialize":
        send({"jsonrpc": "2.0", "id": i, "result": {"protocolVersion": 1, "agentCapabilities": {}}})
    elif m["method"] == "session/new":
        cwd = p["cwd"]
        send({"jsonrpc": "2.0", "id": i, "result": {"sessionId": "s1", "configOptions": [
            {"id": "model", "category": "model"}, {"id": "effort", "category": "thought_level"},
            {"id": "mode", "category": "mode"}]}})
    elif m["method"] == "session/set_config_option":
        note(config=[p["configId"], p["value"]])
        if p["value"] == os.environ.get("FAKE_ACP_REFUSE"):
            send({"jsonrpc": "2.0", "id": i, "error": {"code": -32602, "message": f"unknown value {p['value']}"}})
        else:
            send({"jsonrpc": "2.0", "id": i, "result": {}})
    elif m["method"] == "session/prompt":
        turns += 1
        text = p["prompt"][0]["text"]
        note(prompt=text[:40])
        send({"jsonrpc": "2.0", "id": f"perm{turns}", "method": "session/request_permission", "params": {
            "sessionId": "s1", "toolCall": {"toolCallId": "t", "title": f"write result {turns}"},
            "options": [{"optionId": "no", "kind": "reject_once", "name": "No"},
                        {"optionId": "yes", "kind": "allow_once", "name": "Yes"}]}})
        note(permission=json.loads(sys.stdin.readline())["result"]["outcome"])
        gate = os.environ.get("FAKE_ACP_GATE")
        while turns == 1 and gate and not os.path.exists(gate):
            time.sleep(0.05)
        if turns == 1:
            write_result()(SimpleNamespace(worktree_of=lambda _: cwd), text)
        send({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": "s1", "update": {
            "sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": f"turn {turns} done"}}}})
        send({"jsonrpc": "2.0", "id": i, "result": {"stopReason": "end_turn"}})
