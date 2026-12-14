"""Probe an ACP agent: initialize, then session/new in an empty dir. Sends no prompt (no model tokens).
Usage: python3 eval/acp_probe.py <workdir> <out.json> -- <agent argv...>"""
import json, subprocess, sys, threading, queue, time

workdir, out, argv = sys.argv[1], sys.argv[2], sys.argv[sys.argv.index("--") + 1:]
p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=workdir)
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in p.stdout], daemon=True).start()
stderr = []
threading.Thread(target=lambda: [stderr.append(l) for l in p.stderr], daemon=True).start()
log = {"argv": argv, "notifications": [], "agent_requests": []}


def call(i, method, params, timeout=90):
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params}) + "\n")
    p.stdin.flush()
    end = time.time() + timeout
    while time.time() < end:
        try:
            msg = json.loads(q.get(timeout=end - time.time()))
        except queue.Empty:
            break
        except json.JSONDecodeError:
            continue
        if msg.get("id") == i and "method" not in msg:
            return msg
        if "method" in msg and "id" in msg:  # agent -> client request: refuse, we only probe
            log["agent_requests"].append(msg)
            p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32601, "message": "probe"}}) + "\n")
            p.stdin.flush()
        else:
            log["notifications"].append(msg)
    return {"timeout": method}


log["initialize"] = call(0, "initialize", {
    "protocolVersion": 1,
    "clientCapabilities": {"fs": {"readTextFile": True, "writeTextFile": True}, "terminal": True},
    "clientInfo": {"name": "acp-probe", "version": "0"}})
if "result" in log["initialize"]:
    log["session_new"] = call(1, "session/new", {"cwd": workdir, "mcpServers": []})
time.sleep(2)  # collect late notifications (e.g. available_commands_update)
while not q.empty():
    try:
        log["notifications"].append(json.loads(q.get_nowait()))
    except json.JSONDecodeError:
        pass
p.terminate()
try:
    p.wait(10)
except subprocess.TimeoutExpired:
    p.kill()
log["stderr_tail"] = "".join(stderr)[-2000:]
json.dump(log, open(out, "w"), indent=1, ensure_ascii=False)
print(out, "init:", "ok" if "result" in log["initialize"] else log["initialize"],
      "| session/new:", "ok" if "result" in log.get("session_new", {}) else log.get("session_new"))
