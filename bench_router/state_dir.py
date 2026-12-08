"""Opt-in working folder (--state-dir) for evaluate --format 3, select and route.

The full JSON stays in the folder; stdout gets a compact view. The CLI rebuilds each decision
response from the stored completed stages plus the caller's answer files, so the caller copies
no digests or earlier stages.
"""
import json
from pathlib import Path

from . import routing as r

STATE_VERSION = "1.0"
PROGRESS = ("decision_required", "ok", "no_eligible_profile")  # only these replace the stored assessment
ROUTE_KEYS = ("status", "run_id", "receipt_cwd", "receipt_path", "result_path", "task_outcome", "delivery_state",
              "reassignment", "thread_id", "diagnostic_tail", "invocation", "coordination_key", "reused_receipt")


def _dump(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


def read(path, what):
    if not Path(path).is_file():
        raise r.InputError(f"state-dir: {what} not found ({path})")
    return r.load_json_strict(path, r.SNAPSHOT_MAX_BYTES)


def bind(d, task, host=None, create=False):
    """One folder serves one task and round; refuse any other before writing anything."""
    d, state = Path(d), {"task_id": task["task_id"], "round": task["round"], "task_hash": r.canonical_hash(task)}
    path = d / "state.json"
    if not path.is_file():
        if not create:
            raise r.InputError(f"state-dir: {d} has no assessment; run evaluate --state-dir first")
        d.mkdir(parents=True, exist_ok=True)
        r.atomic_write(path, _dump({"schema_version": STATE_VERSION, **state, "host": host}))
        return
    old = r.load_json_strict(path, r.TASK_MAX_BYTES)
    if {k: old.get(k) for k in state} != state or (create and old.get("host") != host):
        raise r.InputError(f"state-dir: {d} belongs to another task, round or --host; use a new folder")


def pending(assessment):
    if assessment.get("status") != "decision_required":
        return []
    d = assessment.get("decision") or {}
    return d.get("requests") or ([d] if "request" in d else [])


def response(d, answers, model):
    """{"stages": completed (without request) + one record per --answer N=FILE}, or None on the first evaluate."""
    path = Path(d) / "assessment.json"
    if not path.is_file():
        if answers:
            raise r.InputError("--answer: nothing is pending yet; run evaluate --state-dir without answers first")
        return None
    if not answers:
        raise r.InputError(f"state-dir: {d} already holds an assessment; answer its pending requests with "
                           "--answer N=FILE, or use a new folder to start over")
    if not model:
        raise r.InputError("--answer requires --decider-model (the actual model from host metadata)")
    a = r.load_json_strict(path, r.SNAPSHOT_MAX_BYTES)
    packets = pending(a)
    stages = [{k: v for k, v in s.items() if k != "request"} for s in a["decision"].get("completed", [])]
    seen = set()
    for spec in answers:
        index, sep, file = spec.partition("=")
        n = int(index) if index.isascii() and index.isdigit() and len(index) <= 9 else -1
        if not sep or not 0 <= n < len(packets) or n in seen:
            raise r.InputError(f"--answer {spec!r}: N=FILE, N a pending index (0..{len(packets) - 1}), each at most once")
        seen.add(n)
        raw = r.load_json_strict(file, r.TASK_MAX_BYTES)
        if not isinstance(raw, dict) or not isinstance(raw.get("answers"), dict):
            raise r.InputError(f"--answer {spec!r}: file must hold the decider's JSON object with an answers object")
        digest = packets[n]["request_digest"]
        if raw.get("request_digest", digest) != digest:
            raise r.InputError(f"--answer {spec!r}: request_digest does not match pending request {n}")
        stages.append({"request_digest": digest, "provider": "subagent", "model": model, "answers": raw["answers"]})
    return {"stages": stages}


def selection(d):
    """The stored selection, only while it belongs to the current ok assessment."""
    a = read(Path(d) / "assessment.json", "assessment")
    s = read(Path(d) / "select.json", "selection (run select --state-dir)").get("selection") or {}
    if a.get("status") != "ok" or s.get("assessment_digest") != a.get("assessment_digest"):
        raise r.InputError("state-dir: the stored selection does not match the current assessment; run select again")
    return s


def save(cmd, res, d):
    """Persist the full output; True when the folder changed."""
    d = Path(d)
    if cmd == "select":
        r.atomic_write(d / "select.json", _dump(res))
        return True
    if cmd != "evaluate" or res.get("status") not in PROGRESS:
        return False  # route output stays in the run's receipt; failures keep the stored assessment for a retry
    for i, packet in enumerate(pending(res)):  # requests first, so a crash leaves the previous assessment intact
        r.atomic_write(d / f"request-{i}.json", _dump(packet["request"]))
    r.atomic_write(d / "assessment.json", _dump(res))
    (d / "select.json").unlink(missing_ok=True)  # a new assessment invalidates the old selection
    return True


def _codes(warnings):
    return [w.get("code") for w in warnings or []]


def _preflight(entry):
    if not isinstance(entry, dict):
        return entry
    windows = [{k: w.get(k) for k in ("scope", "remaining_percent", "resets_at")} for w in entry.get("windows") or []]
    return {**{k: v for k, v in entry.items() if k not in ("windows", "updated_at", "checked_at")}, "windows": windows}


def view(cmd, res, d, saved):
    d = Path(d)
    if cmd == "select":
        s = res.get("selection") or {}
        return {"status": res.get("status"), "profile": s.get("profile"),
                "assessment_digest": s.get("assessment_digest"), "select_path": str(d / "select.json")}
    if cmd == "route":
        out = {k: res[k] for k in ROUTE_KEYS if res.get(k) is not None}
        out["selected"] = (res.get("selected") or {}).get("profile")
        out["warnings"] = [{"code": w.get("code"), "message": w.get("message")} for w in res.get("warnings") or []]
        return out
    status = res.get("status")
    out = {"status": status, "assessment_path": str(d / "assessment.json"), "assessment_saved": saved,
           "warnings": _codes(res.get("warnings"))}
    excluded = {}
    for c in res.get("candidates") or []:
        for code in {x.get("code") for x in c.get("constraints") or [] if not x.get("passed")}:
            excluded.setdefault(code, []).append(c.get("profile"))
    # Name the few profiles a code excludes (e.g. one quota-low profile); only count bulk exclusions.
    out["excluded"] = {code: ps if len(ps) <= 5 else len(ps) for code, ps in excluded.items()}
    if status == "decision_required":
        out["pending"] = [{"index": i, **{k: p.get(k) for k in ("stage", "request_digest", "provider", "agent", "model", "reason")},
                           "request_path": str(d / f"request-{i}.json")} for i, p in enumerate(pending(res))]
        out["completed"] = len((res.get("decision") or {}).get("completed") or [])
        return out
    ev = res.get("evidence") or {}
    details, relevance, scopes = (ev.get(k) or {} for k in ("comparison_details", "relevance", "comparison_scopes"))
    out.update(reason=(res.get("decision") or {}).get("reason"), availability_verified=res.get("availability_verified"),
               recommendation=res.get("recommendation"), certainty=ev.get("certainty"))
    out["comparisons"] = {uid: {"winners": winners, "status": (details.get(uid) or {}).get("status"),
                                "grade": (relevance.get(uid) or {}).get("grade"), "scope": scopes.get(uid)}
                          for uid, winners in (ev.get("comparisons") or {}).items()}
    groups = {}  # eligible profiles sharing suitability and diagnostics (pending_conditions included) print once
    for c in res.get("candidates") or []:
        if c.get("eligible"):
            key = ((c.get("suitability") or {}).get("status"), tuple(c.get("diagnostics") or []))
            groups.setdefault(key, []).append(c.get("profile"))
    out["candidates"] = [{"suitability": status, "needs_accept_provisional": status in ("provisional", "alternative"),
                          "diagnostics": list(diagnostics), "profiles": profiles}
                         for (status, diagnostics), profiles in groups.items()]
    preflight, shared = res.get("preflight") or {}, {}  # profiles on one account share one quota observation
    for p in (p for ps in groups.values() for p in ps if p in preflight):
        shared.setdefault(json.dumps(_preflight(preflight[p]), sort_keys=True), []).append(p)
    out["preflight"] = [{"profiles": ps, "observation": json.loads(k)} for k, ps in shared.items()]
    return out
