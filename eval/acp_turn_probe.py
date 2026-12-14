"""Live ACP turn checks against one agent (spends a few small prompts on the chosen model).

Checks: (1) output chunks pair with stopReason and the next turn remembers the first,
(2) session/cancel ends a turn as `cancelled` and the session takes a new prompt,
(3) whether a file write in the given mode raises session/request_permission (answered allow_once),
(4) session/fork with a cwd in another git worktree: accepted? context kept? where does a write land?
The client advertises no fs/terminal, so agents use their own tools.

Usage: python3 eval/acp_turn_probe.py <out.json> --model M --effort-id ID --effort V --mode MODE -- <agent argv...>
"""
import argparse, json, os, pathlib, queue, subprocess, sys, tempfile, threading, time

TURN_S = 180


class Conn:
    def __init__(self, argv, cwd):
        self.p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, cwd=cwd)
        self.q, self.err, self.n = queue.Queue(), [], 0
        threading.Thread(target=lambda: [self.q.put(l) for l in self.p.stdout], daemon=True).start()
        threading.Thread(target=lambda: [self.err.append(l) for l in self.p.stderr], daemon=True).start()

    def send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def call(self, method, params, on_update=None, timeout=TURN_S):
        """Send a request; answer agent requests; return (response, updates, agent_requests)."""
        self.n += 1
        rid = self.n
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        updates, asked, end = [], [], time.time() + timeout
        while time.time() < end:
            try:
                msg = json.loads(self.q.get(timeout=max(0.1, end - time.time())))
            except queue.Empty:
                break
            except json.JSONDecodeError:
                continue
            if msg.get("id") == rid and "method" not in msg:
                return msg, updates, asked
            if "method" in msg and "id" in msg:
                asked.append(msg)
                self.send(answer(msg))
            elif msg.get("method") == "session/update":
                updates.append(msg["params"])
                if on_update:
                    on_update(msg["params"])
        return {"timeout": method}, updates, asked

    def close(self):
        self.p.terminate()
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.kill()


def answer(req):
    if req["method"] == "session/request_permission":
        opts = req["params"].get("options", [])
        pick = next((o for o in opts if o.get("kind") == "allow_once"), opts[0] if opts else None)
        outcome = {"outcome": "selected", "optionId": pick["optionId"]} if pick else {"outcome": "cancelled"}
        return {"jsonrpc": "2.0", "id": req["id"], "result": {"outcome": outcome}}
    return {"jsonrpc": "2.0", "id": req["id"], "error": {"code": -32601, "message": "not offered by probe"}}


def text(updates):
    return "".join(u["update"].get("content", {}).get("text", "") for u in updates
                   if u["update"].get("sessionUpdate") == "agent_message_chunk")


def kinds(updates):
    out = {}
    for u in updates:
        k = u["update"].get("sessionUpdate")
        out[k] = out.get(k, 0) + 1
    return out


def turn(c, sid, prompt, **kw):
    resp, ups, asked = c.call("session/prompt", {"sessionId": sid, "prompt": [{"type": "text", "text": prompt}]}, **kw)
    return {"prompt": prompt, "stopReason": resp.get("result", {}).get("stopReason"),
            "error": resp.get("error") or resp.get("timeout"), "text": text(ups)[-400:], "updates": kinds(ups),
            "agent_requests": [{"method": a["method"], "options": [o.get("kind") for o in a["params"].get("options", [])]}
                               for a in asked]}


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--model", required=True)
    ap.add_argument("--effort-id", required=True)
    ap.add_argument("--effort", required=True)
    ap.add_argument("--mode", required=True)
    args, argv = ap.parse_known_args(sys.argv[1:sys.argv.index("--")])[0], sys.argv[sys.argv.index("--") + 1:]

    root = pathlib.Path(tempfile.mkdtemp(prefix="acp-turn-"))
    a, b = root / "a", root / "b"
    a.mkdir()
    git(a, "init", "-q")
    (a / "README.md").write_text("probe\n")
    git(a, "add", ".")
    git(a, "-c", "user.name=probe", "-c", "user.email=probe@invalid", "commit", "-qm", "init")
    git(a, "worktree", "add", "-q", str(b))

    log = {"argv": argv, "root": str(root), "model": args.model, "effort": args.effort, "mode": args.mode}
    c = Conn(argv, a)
    try:
        init, _, _ = c.call("initialize", {"protocolVersion": 1, "clientCapabilities": {},
                                           "clientInfo": {"name": "acp-turn-probe", "version": "0"}}, timeout=90)
        new, _, _ = c.call("session/new", {"cwd": str(a), "mcpServers": []}, timeout=90)
        sid = new["result"]["sessionId"]
        log["config"] = {}
        for cid, val in (("model", args.model), (args.effort_id, args.effort), ("mode", args.mode)):
            r, _, _ = c.call("session/set_config_option", {"sessionId": sid, "configId": cid, "value": val}, timeout=60)
            cur = {o["id"]: o.get("currentValue") for o in r.get("result", {}).get("configOptions", [])}
            log["config"][cid] = cur.get(cid) if "result" in r else r.get("error")

        # 1. pairing + memory
        log["c1_remember"] = turn(c, sid, "Remember the code word ZEBRA-42. Reply with only: OK")
        log["c1_recall"] = turn(c, sid, "What is the code word? Reply with only the code word.")

        # 2. cancel mid-turn, then reuse the session
        sent = {"t": None}
        start = time.time()

        def cancel_once(_u):
            if sent["t"] is None:
                sent["t"] = round(time.time() - start, 2)
                c.send({"jsonrpc": "2.0", "method": "session/cancel", "params": {"sessionId": sid}})
        log["c2_cancel"] = turn(c, sid, "Write the integers 1 to 2000, one per line, with no other text.",
                                on_update=cancel_once)
        log["c2_cancel"]["cancel_sent_after_s"] = sent["t"]
        log["c2_after"] = turn(c, sid, "Reply with only: DONE")

        # 3. permission on a file write in the chosen mode
        log["c3_write"] = turn(c, sid, "Create a file named note.txt in the current directory containing the word hello. "
                                       "Do nothing else.")
        log["c3_write"]["file_in_a"] = (a / "note.txt").exists()

        # 4. fork into the other worktree
        fork, _, _ = c.call("session/fork", {"sessionId": sid, "cwd": str(b), "mcpServers": []}, timeout=90)
        log["c4_fork"] = {"result": "ok" if "result" in fork else fork.get("error") or fork}
        if "result" in fork:
            fid = fork["result"]["sessionId"]
            log["c4_fork"]["new_id"] = fid != sid
            log["c4_recall"] = turn(c, fid, "What is the code word? Reply with only the code word.")
            log["c4_write"] = turn(c, fid, "Create a file named fork.txt in the current directory containing the word x. "
                                           "Do nothing else.")
            log["c4_write"]["file_in_a"] = (a / "fork.txt").exists()
            log["c4_write"]["file_in_b"] = (b / "fork.txt").exists()
    except Exception as e:  # keep partial evidence
        log["exception"] = repr(e)
    finally:
        c.close()
        log["stderr_tail"] = "".join(c.err)[-1500:]
        json.dump(log, open(args.out, "w"), indent=1, ensure_ascii=False)
    print(args.out)


if __name__ == "__main__":
    main()
