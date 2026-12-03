"""Policy-8 grade calibration on the holdout (wiki todo t8).

The holdout comparison in eval/relevance.py graded every retrieved unit, including the agent-signal units that
production sets aside before grading (decision.evaluations: agent_reliability_only). This script keeps only the
units production would grade. It runs policy 8 once on the odd-indexed holdout cases, which eval/relevance.py
did not use, and scores keep rules on both halves. Even half: responses from results/relevance-policy8 (the
half the contradiction rule was found on). Odd half: new responses (validation).

Rule fixed before the odd run: adopt grade_or_basis if, on the odd half, its recall is higher than policy8's
and its precision is not lower by more than 0.02. Gold labels are an unreviewed Claude draft.

Usage:
  python3 eval/relevance_calibration.py run    # one decider call per odd case without a saved response
  python3 eval/relevance_calibration.py score
  python3 eval/relevance_calibration.py relabel  # agreement with the second label pass, and scores on it
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import relevance as rel  # noqa: E402  (also puts the repository root on sys.path)
from relevance import decision, provider, r, retrieval  # noqa: E402

OUT = HERE / "results" / "relevance-policy8-calibration"
EVEN = HERE / "results" / "relevance-policy8"
RELABEL = HERE / "retrieval_cases_holdout_relabel.json"  # second label pass (wiki todo t9)
# Keep a unit when ... (grade, basis); a basis that does not start with "__" names a matched requirement.
RULES = {
    "keep_all": lambda grade, basis: True,
    "policy8": lambda grade, basis: grade in decision.APPLICABLE_GRADES,
    "grade_or_basis": lambda grade, basis: grade in decision.APPLICABLE_GRADES or not basis.startswith("__"),
    "basis_only": lambda grade, basis: not basis.startswith("__"),
}


def all_cases():
    prev, retrieval.CASES = retrieval.CASES, rel.HOLDOUT_CASES
    try:
        cases = retrieval.load_cases(labeled_only=True)
    finally:
        retrieval.CASES = prev
    if len(cases) != 30:
        raise r.InputError(f"holdout: expected 30 labeled cases, got {len(cases)}")
    return cases


def gradable(units, index):
    """The units decision.evaluations would send to the decider."""
    always = {f"{a}:{v}" for a, vs in index["facets"].items() for v, f in vs.items() if f["detect"] == "rule:always"}
    return [u for u in units if not u["facets"].get("agent_signal")
            and set(u["matched_facets"]) - always and u["status"] == "current"]


def odd_packets(cases, index):
    packets, skipped = [], []
    for i, case in enumerate(cases):
        if i % 2 == 0:
            continue
        units = gradable(rel.candidate_units_for_case(case, index)[1], index)
        if not units:
            skipped.append(case["id"])
            continue
        req = decision.comparison_request(rel._case_analysis(case), rel._synthetic_evaluation(units), index)
        packets.append({"id": case["id"], "index": i, "request_digest": r.canonical_hash(req), "request": req})
    return packets, skipped


def run(index=None, decide_fn=None):
    index = rel.load_bundled_index() if index is None else index
    decide_fn = provider.decide if decide_fn is None else decide_fn
    packets, skipped = odd_packets(all_cases(), index)
    rel._write_json(OUT / "packets.json", {"index_wiki_hash": index["wiki_hash"], "skipped_no_gradable_units": skipped,
                                           "cases": packets})
    path = OUT / "responses.json"
    store = json.loads(path.read_text("utf-8")) if path.exists() else {}
    called = 0
    for p in packets:
        if store.get(p["id"], {}).get("request_digest") == p["request_digest"]:
            continue
        called += 1
        res = decide_fn(p["request"], host="claude")
        if not isinstance(res, dict) or res.get("status") != "ok":
            raise r.InputError(f"{p['id']}: decider returned {res.get('status') if isinstance(res, dict) else res!r}")
        store[p["id"]] = {"request_digest": p["request_digest"], "provider": res.get("provider"), "model": res.get("model"),
                          "answers": provider.validate_response(p["request"], res), "usage": res.get("usage", {})}
        rel._write_json(path, store)
    return called, len(packets), skipped


def pairs(packets, answers_by_case, gold_by_case):
    """(gold gain, grade, basis) for every graded non-agent-signal unit."""
    out = []
    for p in packets:
        answers = answers_by_case[p["id"]]
        for suite in p["request"]["state"]["suites"].values():
            for uid, desc in suite.items():
                if desc["facets"].get("agent_signal"):
                    continue
                out.append((gold_by_case[p["id"]].get(uid, 0), answers[f"relevance:{uid}"]["choice"],
                            answers[f"basis:{uid}"]["choice"]))
    return out


def score_rows(rows):
    rel_n, gain2, zero = (sum(1 for g, *_ in rows if test(g)) for test in (lambda g: g > 0, lambda g: g == 2, lambda g: g == 0))
    result = {}
    for name, keep in RULES.items():
        kept = [g for g, grade, basis in rows if keep(grade, basis)]
        result[name] = {"kept": len(kept), "precision": round(sum(g > 0 for g in kept) / len(kept), 3) if kept else None,
                        "recall": round(sum(g > 0 for g in kept) / rel_n, 3) if rel_n else None,
                        "gain2_recall": round(sum(g == 2 for g in kept) / gain2, 3) if gain2 else None,
                        "gain0_rejected": f"{zero - sum(g == 0 for g in kept)}/{zero}"}
    return {"pairs": len(rows), "rules": result}


def score(gold=None, name="scores.json", **extra):
    gold = {c["id"]: c["units"] for c in all_cases()} if gold is None else gold
    even_p = json.loads((EVEN / "packets.json").read_text("utf-8"))["cases"]
    even_r = json.loads((EVEN / "responses.json").read_text("utf-8"))["responses"]
    even = pairs([{"id": c["id"], "request": c["requests"]["8"]["request"]} for c in even_p],
                 {cid: v["8"]["answers"] for cid, v in even_r.items()}, gold)
    odd_meta = json.loads((OUT / "packets.json").read_text("utf-8"))
    odd_r = json.loads((OUT / "responses.json").read_text("utf-8"))
    if {p["id"] for p in odd_meta["cases"]} - set(odd_r):
        raise r.InputError("odd half incomplete: run first")
    odd = pairs(odd_meta["cases"], {cid: v["answers"] for cid, v in odd_r.items()}, gold)
    odd_s = score_rows(odd)
    p8, gb = odd_s["rules"]["policy8"], odd_s["rules"]["grade_or_basis"]
    adopt = gb["recall"] > p8["recall"] and gb["precision"] >= p8["precision"] - 0.02
    usage = {k: sum(v["usage"].get(k, 0) for v in odd_r.values()) for k in ("input_tokens", "output_tokens")}
    scores = {"disclaimer": rel.DISCLAIMER, "model": sorted({v["model"] for v in odd_r.values()}),
              "skipped_no_gradable_units": odd_meta["skipped_no_gradable_units"], "calls": len(odd_r), "usage": usage,
              "even_dev": score_rows(even), "odd_validation": odd_s, "adopt_grade_or_basis": adopt, **extra}
    rel._write_json(OUT / name, scores)
    return scores


def weighted_kappa(a, b, k=3):
    """Linear-weighted Cohen's kappa for two equally long lists of ordinal labels 0..k-1."""
    n = len(a)
    observed = sum(abs(x - y) for x, y in zip(a, b)) / n
    expected = sum(abs(i - j) * a.count(i) * b.count(j) for i in range(k) for j in range(k)) / n ** 2
    return round(1 - observed / expected, 3) if expected else None


def relabel():
    """Agreement of the second label pass with the draft labels, then the same scores on the second pass."""
    doc = json.loads(RELABEL.read_text("utf-8"))
    cases = all_cases()
    draft = {c["id"]: c["units"] for c in cases}
    known = {u for c in cases for u in c["units"]}  # a unit the draft never lists was added after it, not judged 0
    both = [(cid, uid, draft[cid].get(uid, 0), g) for cid, units in doc["units"].items() for uid, g in units.items()]

    def agree(rows):
        d, s = [x[2] for x in rows], [x[3] for x in rows]
        return {"pairs": len(rows), "exact": round(sum(x == y for x, y in zip(d, s)) / len(rows), 3),
                "weighted_kappa": weighted_kappa(d, s),
                "relevant_or_not_kappa": weighted_kappa([min(x, 1) for x in d], [min(x, 1) for x in s], 2),
                "draft_rows_by_second_columns": [[sum((x, y) == (i, j) for x, y in zip(d, s)) for j in range(3)]
                                                 for i in range(3)]}

    agreement = {**agree(both), "units_added_after_draft": sorted({x[1] for x in both} - known),
                 "units_in_draft_only": agree([x for x in both if x[1] in known]),
                 "disagreements": [f"{cid} {uid}: draft {x}, second {y}" for cid, uid, x, y in both if x != y]}
    mixed = score({cid: {uid: draft[cid].get(uid, 0) if uid in known else g for uid, g in units.items()}
                   for cid, units in doc["units"].items()}, "scores-relabel.json")
    scores = score(doc["units"], "scores-relabel.json", disclaimer=doc["_note"], agreement=agreement,
                   draft_with_second_pass_for_added_units={k: mixed[k] for k in (
                       "even_dev", "odd_validation", "adopt_grade_or_basis")})
    if scores["even_dev"]["pairs"] + scores["odd_validation"]["pairs"] != len(both):
        raise r.InputError("the second label pass does not cover the scored pairs")
    return scores


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "score", "relabel"])
    args = ap.parse_args(argv)
    try:
        if args.cmd == "run":
            called, n, skipped = run()
            print(f"ok: {called} calls, {n} odd cases with gradable units, skipped (none to grade): {skipped}")
        else:
            print(json.dumps(relabel() if args.cmd == "relabel" else score(), indent=1))
        return 0
    except r.InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
