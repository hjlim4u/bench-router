"""Refresh, last-good and same-vendor proxy regressions; no network."""
import argparse
import contextlib
import copy
import io
import json
import math
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

from bench_router import cli, data, decision, decision_provider, evidence, routing as r
from eval import relevance
from test_p0 import NOW, MAPPING, config, profile, snapshot, index_fixture
from test_p1 import FakeHTTP, ENV


class EvidencePolicy(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.ps = [profile("target", model_id="gpt-6-luna", reasoning_effort="medium"),
                   profile("near", model_id="gpt-6-luna", reasoning_effort="low"),
                   profile("far", model_id="gpt-6-astra", reasoning_effort="medium"),
                   profile("other", model_id="claude-opus-5-5", reasoning_effort="medium")]
        self.cfg = config(self.ps)
        self.task = r.validate_task({"schema_version": "1.0", "task_id": "policy", "round": 1,
                                    "cwd": str(self.root), "summary": "fix", "prompt": "fix",
                                    "facets": {"task": ["coding"]}, "priority": "cost"})
        self.snap = snapshot({"target": {}, "near": {"u/coding": .4},
                              "far": {"u/coding": .9}, "other": {"u/coding": .99}}, self.ps)
        for pid, sp in self.snap["profiles"].items():
            for row in sp["evidence"].values():
                row["conditions"] = {"suite": "test", "subset": "coding", "metric": "rate",
                                     "direction": "higher", "reasoning_effort": next(
                                         p["reasoning_effort"] for p in self.ps if p["id"] == pid)}

    def cell(self, pid="target", now=NOW):
        table = evidence.build(self.task, self.cfg, self.snap, [], index_fixture(), now)
        return next(u for u in table["units"] if u["id"] == "u/coding")["profiles"][pid]

    def test_nearby_same_model_precedes_stronger_or_cross_vendor_score(self):
        cell = self.cell()
        self.assertEqual(cell["raw"], .4)
        self.assertEqual(cell["proxy"]["donor_profile"], "near")
        self.assertEqual(cell["proxy"]["measured_effort"], "low")
        self.assertFalse(cell["exact_profile"])
        self.assertFalse(cell["effort_matches"])
        self.assertEqual(cell["scope"], "model_proxy")
        self.assertEqual(cell["conditions"], self.snap["profiles"]["near"]["evidence"]["u/coding"]["conditions"])

    def test_missing_requires_recent_check_but_failed_refresh_keeps_last_good(self):
        now = NOW + timedelta(hours=1)
        self.assertEqual(self.cell(now=now)["missing_reason"], "no_observation")
        self.snap["sources"]["syn"].update(last_attempt_at=now.isoformat(), last_error="HTTP 503")
        cell = self.cell(now=now)
        self.assertEqual(cell["raw"], .4)
        self.assertTrue(cell["stale"])
        self.assertEqual(cell["proxy"]["refresh_result"], "failed")
        self.assertEqual(self.cell(now=NOW + timedelta(days=8))["missing_reason"], "no_observation")

    def test_no_cross_vendor_or_unknown_vendor_proxy(self):
        for pid in ("near", "far"):
            self.snap["profiles"][pid]["evidence"] = {}
        self.assertEqual(self.cell()["missing_reason"], "no_observation")
        p = self.ps[0]
        p["model_id"] = "private-model"
        self.snap["profiles"][p["id"]]["fingerprint"] = r.profile_fingerprint(p)
        self.assertEqual(self.cell()["missing_reason"], "no_observation")

    def test_nearby_model_and_nearest_measured_effort_are_explicit_proxies(self):
        self.snap["profiles"]["near"]["evidence"] = {}
        self.assertEqual(self.cell()["proxy"]["donor_model"], "gpt-6-astra")
        donor = profile("close-effort", model_id="gpt-6-luna", reasoning_effort="high")
        self.ps.append(donor)
        self.snap["profiles"][donor["id"]] = {
            "fingerprint": r.profile_fingerprint(donor),
            "evidence": {"u/coding": {**self.snap["profiles"]["far"]["evidence"]["u/coding"],
                                      "conditions": {"reasoning_effort": "high"}}}}
        self.ps[0]["reasoning_effort"] = "xhigh"
        self.snap["profiles"]["target"]["fingerprint"] = r.profile_fingerprint(self.ps[0])
        self.snap["profiles"]["near"]["evidence"]["u/coding"] = {
            **self.snap["profiles"][donor["id"]]["evidence"]["u/coding"],
            "conditions": {"reasoning_effort": "low"}}
        self.assertEqual(self.cell()["proxy"]["donor_profile"], "close-effort")

    def test_measured_zero_is_never_imputed(self):
        self.snap["profiles"]["target"]["evidence"]["u/coding"] = {
            **self.snap["profiles"]["near"]["evidence"]["u/coding"], "raw": 0, "normalized": 0}
        cell = self.cell()
        self.assertEqual(cell["raw"], 0)
        self.assertNotIn("proxy", cell)

    def test_stale_observed_value_remains_until_max_stale(self):
        self.assertIsNone(self.cell("near", NOW + timedelta(hours=1))["missing_reason"])
        self.assertEqual(self.cell("near", NOW + timedelta(days=8))["missing_reason"], "max_stale_exceeded")

    def test_partial_protocol_group_survives_missing_candidate(self):
        fits = {p["id"]: {"status": "documented"} for p in self.ps}
        ev = decision.evaluations(self.task, {"facets": [{"axis": "task", "value": "coding"}]},
                                  fits, self.cfg, self.snap, [], index_fixture(), NOW + timedelta(hours=1))
        self.assertEqual(ev["comparisons"]["u/coding"], ["other"])
        self.assertNotIn("target", ev["units"]["u/coding"]["comparison_profiles"])
        self.assertEqual(ev["missing"]["target"]["u/coding"], "no_observation")
        row = ev["observations"]["near"]["u/coding"]
        incompatible = {**row, "conditions": {**row["conditions"], "subset": "different"}}
        self.assertFalse(decision._model_comparable(row, incompatible))
        ev["relevance"] = {"u/coding": {"grade": "one_step_indirect"}}
        self.assertNotIn("task_specific_evaluation_missing", decision.candidate_diagnostics({"evaluation": ev}, "near", {}))
        self.assertIn("task_specific_evaluation_missing", decision.candidate_diagnostics({"evaluation": ev}, "target", {}))

    def test_v220_cross_model_proxy_is_shown_but_not_compared(self):
        fits = {p["id"]: {"status": "documented"} for p in self.ps}
        evaluate = lambda: decision.evaluations(self.task, {"facets": [{"axis": "task", "value": "coding"}]},
                                                fits, self.cfg, self.snap, [], index_fixture(), NOW)
        self.snap["profiles"]["other"]["evidence"]["u/coding"]["raw"] = .5
        ev = evaluate()  # target borrows near's .4: same model, other effort, still compared
        self.assertEqual(ev["observations"]["target"]["u/coding"]["proxy"]["donor_profile"], "near")
        self.assertIn("target", ev["units"]["u/coding"]["comparison_profiles"])
        self.snap["profiles"]["near"]["evidence"] = {}
        ev = evaluate()  # target now borrows far's .9 from another model and would tie it
        row = ev["observations"]["target"]["u/coding"]
        self.assertEqual((row["raw"], row["proxy"]["donor_model"]), (.9, "gpt-6-astra"))
        self.assertNotIn("target", ev["units"]["u/coding"]["comparison_profiles"])
        self.assertEqual(ev["comparisons"]["u/coding"], ["far"])
        self.snap["profiles"]["other"]["evidence"] = {}
        ev = evaluate()  # far alone is left: the unit falls to the existing enough rule
        self.assertEqual(ev["prefiltered_units"]["u/coding"], "no_comparable_observations")
        self.assertIn("u/coding", ev["observations"]["target"])

    def test_refresh_failure_metadata_survives_snapshot_and_status(self):
        cfg = config([profile("p", model_id="model-a")])
        data.refresh(self.root, cfg, MAPPING, {"aa": {"m-a": "model-a"}}, NOW,
                     only="aa", get_json=FakeHTTP(), env=ENV)
        later = NOW + timedelta(hours=25)
        report = data.refresh(self.root, cfg, MAPPING, {"aa": {"m-a": "model-a"}}, later,
                              only="aa", get_json=FakeHTTP(fail_page=1), env=ENV)
        self.assertEqual(report["status"], "failed")
        snap, _ = r.load_snapshot(self.root)
        source = r.source_status(snap, later)["aa"]
        self.assertEqual(source["refresh_result"], "failed")
        self.assertTrue(source["stale"])
        self.assertFalse(source["excluded"])
        status = data.status(self.root, later)["sources"]["aa"]
        for key, value in source.items():
            self.assertEqual(status[key], value, key)
        db = data.open_db(self.root / "bench-router.db")
        self.addCleanup(db.close)
        db.execute("INSERT INTO sources(id,last_attempt_at,last_error) VALUES ('mg',?,?)", (later.isoformat(), "failed"))
        db.commit()
        never = data.status(self.root, later)["sources"]["mg"]
        self.assertTrue(never["excluded"])
        self.assertEqual(never["refresh_result"], "failed")

    def test_refresh_boundary_is_fresh(self):
        cfg = config([profile("p")])
        data.refresh(self.root, cfg, MAPPING, {}, NOW, only="aa", get_json=FakeHTTP(), env=ENV)
        http = FakeHTTP()
        report = data.refresh(self.root, cfg, MAPPING, {}, NOW + timedelta(hours=23),  # skip slack: ttl_hours - 1
                              only="aa", get_json=http, env=ENV)
        self.assertEqual(report["sources"]["aa"]["result"], "skipped_fresh")
        self.assertEqual(http.calls, [])
        self.assertFalse(data.status(self.root, NOW + timedelta(hours=24))["sources"]["aa"]["stale"])

    def test_explicit_refresh_precedes_snapshot_read_and_cannot_change_replay(self):
        args = argparse.Namespace(task="task", context=None, selection=None, decision_response=None,
                                  config_dir=self.root, cache_dir=self.root, refresh=False,
                                  cmd="evaluate", format="2")
        with mock.patch.object(r, "load_json_strict", return_value=self.task), \
             mock.patch.object(r, "validate_task", return_value=self.task), \
             mock.patch.object(cli, "_config", return_value=(self.cfg, MAPPING)), \
             mock.patch.object(r, "load_snapshot", return_value=(None, [])) as load, \
             mock.patch.object(data, "refresh", return_value={"status": "partial_failure"}) as refresh:
            cli._load(args)
            refresh.assert_not_called()
            args.refresh = True
            refresh.side_effect = lambda *a, **kw: (load.reset_mock() or {"status": "partial_failure"})
            result = cli._load(args)
            load.assert_called_once()
            self.assertEqual(result["benchmark_refresh"]["status"], "partial_failure")
            args.decision_response = "response"
            with self.assertRaisesRegex(r.InputError, "initial assessment"):
                cli._load(args)
            self.assertEqual(refresh.call_count, 1)
            args.decision_response = None
            refresh.side_effect = data.LockBusy("refresh busy")
            load.reset_mock()
            self.assertEqual(cli._load(args)["status"], "conflict")
            load.assert_not_called()

    def test_priority_reaches_vendor_analysis(self):
        request = decision.analysis_request(self.task, index_fixture(), {})
        answers = {k: {"choice": "unknown"} for k in decision.WORKLOADS}
        self.assertEqual(decision._analysis(self.task, request, answers)["requirements"]["priority"], "cost")

    def test_interactive_guide_conditions_are_sent_with_the_starting_point(self):
        guide = decision.load_guidelines()
        request = decision.guidance_request({"requirements": {"priority": "balanced"}}, "openai", guide)
        criteria = request["questions"]["guidance:openai"]["criteria"]
        self.assertEqual(criteria["gpt-6-luna:medium"], "Software engineering; Balanced: Fix a well-scoped bug")
        self.assertIn("Higher quality outputs", criteria["gpt-6-luna:high"])

    def test_model_gap_effort_is_available_for_profile_matching(self):
        rows = data.parse_mg({"benchmarks": [{"id": "test", "variants": ["main"]}],
                              "scores": [{"benchmark_id": "test", "variant": "main", "model_id": "gpt-6-luna",
                                          "value": .4, "effort": "high", "date_observed": NOW.isoformat()}]})
        self.assertEqual(rows[0]["reasoning_effort"], "high")
        self.assertEqual(rows[0]["conditions"]["reasoning_effort"], "high")


def _synthetic_relevance_index(unit_ids):
    return {
        "schema_version": evidence.INDEX_SCHEMA_VERSION,
        "wiki_hash": "0" * 64,
        "facets": {
            "task": {
                "coding": {"desc": "Write or edit software code", "detect": "self", "evidence": "official"},
            }
        },
        "units": {
            uid: {
                "desc": f"Synthetic benchmark {uid}",
                "metric": "pass_rate",
                "status": "current",
                "adoption": "active",
                "page": f"entities/benchmarks/{uid.replace('/', '-')}.md",
                "facets": {"task": ["coding"]},
            }
            for uid in unit_ids
        },
        "postings": {"task:coding": list(unit_ids)},
    }


def _fake_relevance_reply(request, *, provider="jev", model="jev-fake", in_tok=100, out_tok=20):
    answers = {}
    for qid, q in request["questions"].items():
        if q["type"] == "noul":
            answers[qid] = {"type": "noul", "noul": 0.9}
        elif qid.startswith("relevance:"):
            answers[qid] = {"type": "choice", "choice": "direct"}
        else:
            primary = [opt for opt in q["criteria"] if opt not in relevance.OLD_RELEVANCE_BASES]
            answers[qid] = {"type": "choice", "choice": primary[0] if primary else "__supporting__"}
    return {
        "status": "ok",
        "provider": provider,
        "model": model,
        "answers": answers,
        "usage": {"input_tokens": in_tok, "output_tokens": out_tok},
    }


class RelevanceHoldout(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_v01_relevance_holdout_packets_have_fixed_candidates(self):
        out_a = self.root / "packets_a"
        out_b = self.root / "packets_b"
        with mock.patch.object(decision_provider, "decide", side_effect=AssertionError("provider must not be called")), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(relevance.main(["packets", "--out", str(out_a)]), 0)
            self.assertEqual(relevance.main(["packets", "--out", str(out_b)]), 0)

        raw_a = (out_a / "packets.json").read_text("utf-8")
        self.assertEqual(raw_a, (out_b / "packets.json").read_text("utf-8"))
        self.assertNotIn("__p1__", raw_a)
        packets = json.loads(raw_a)
        self.assertEqual(packets["case_indices"], list(range(0, 30, 2)))
        self.assertEqual(len(packets["cases"]), 15)

        all_holdout = json.loads(relevance.HOLDOUT_CASES.read_text("utf-8"))["cases"]
        expected_cases = [all_holdout[i] for i in range(0, 30, 2)]
        self.assertEqual(packets["case_ids"], [c["id"] for c in expected_cases])

        index = relevance.load_bundled_index()
        for case, pkt in zip(expected_cases, packets["cases"]):
            expected_cands, _ = relevance.retrieval.run_filter(case, set(case["facets_required"]), index, {})[:2]
            self.assertEqual(pkt["candidate_units"], expected_cands)
            self.assertEqual(set(pkt["requests"]), {"7", "8"})
            req7, req8 = pkt["requests"]["7"]["request"], pkt["requests"]["8"]["request"]
            self.assertEqual(pkt["requests"]["7"]["request_digest"], r.canonical_hash(req7))
            self.assertEqual(pkt["requests"]["8"]["request_digest"], r.canonical_hash(req8))
            expected_qs = {f"{kind}:{uid}" for uid in expected_cands for kind in ("relevance", "basis")}
            self.assertEqual(set(req7["questions"]), expected_qs)
            self.assertEqual(set(req8["questions"]), expected_qs)
            self.assertEqual(req7["state"]["suites"], req8["state"]["suites"])
            self.assertEqual(req7["state"]["requirement_definitions"], req8["state"]["requirement_definitions"])
            self.assertIn("at least 0.8", req7["state"]["instructions"])
            for uid in expected_cands:
                self.assertEqual(req7["questions"][f"relevance:{uid}"]["type"], "noul")
                self.assertEqual(req8["questions"][f"relevance:{uid}"]["type"], "choice")
                self.assertEqual(set(req8["questions"][f"relevance:{uid}"]["criteria"]), set(relevance.ALL_GRADES))
            # Gold unit gains must never leak into the semantic requests or packet entries.
            self.assertNotIn("units", pkt)
            for req in (req7, req8):
                self.assertNotIn("units", req["state"]["requirements"])

    def test_v02_relevance_holdout_reproduces_old_acceptance(self):
        idx = _synthetic_relevance_index(["u/a", "u/b", "u/c", "u/d"])
        case = {"id": "c1", "summary": "Fix bug", "prompt": "Fix the parser", "context_files": [],
                "facets_required": ["task:coding"], "units": {"u/a": 2}}
        cands, units = relevance.candidate_units_for_case(case, idx)
        analysis = relevance._case_analysis(case)
        ev = relevance._synthetic_evaluation(units)
        req7 = relevance.old_comparison_request(analysis, ev, idx)
        req8 = decision.comparison_request(analysis, ev, idx)

        ans7 = {
            "relevance:u/a": {"type": "noul", "noul": 0.8},
            "basis:u/a": {"type": "choice", "choice": "task:coding"},
            "relevance:u/b": {"type": "noul", "noul": 0.79},
            "basis:u/b": {"type": "choice", "choice": "task:coding"},
            "relevance:u/c": {"type": "noul", "noul": 0.95},
            "basis:u/c": {"type": "choice", "choice": "__supporting__"},
            "relevance:u/d": {"type": "noul", "noul": 0.95},
            "basis:u/d": {"type": "choice", "choice": "task:coding"},
        }
        decision_provider.validate_response(req7, {"answers": ans7})
        rec7 = relevance.old_relevance_records(req7, ans7, ev)
        self.assertTrue(rec7["u/a"]["accepted"])
        self.assertFalse(rec7["u/b"]["accepted"])
        self.assertIn("insufficient assessed relevance", rec7["u/b"]["reason"])
        self.assertFalse(rec7["u/c"]["accepted"])
        self.assertEqual(rec7["u/c"]["reason"], relevance.OLD_RELEVANCE_BASES["__supporting__"])
        self.assertTrue(rec7["u/d"]["accepted"])
        self.assertEqual(relevance.rank_policy7(cands, rec7), ["u/d", "u/a"])

        # Ties break by unit ID ascending.
        rec7["u/a"]["score"] = 0.95
        self.assertEqual(relevance.rank_policy7(cands, rec7), ["u/a", "u/d"])

        ans8 = {
            "relevance:u/a": {"type": "choice", "choice": "two_steps_indirect"},
            "basis:u/a": {"type": "choice", "choice": "__supporting__"},
            "relevance:u/b": {"type": "choice", "choice": "direct"},
            "basis:u/b": {"type": "choice", "choice": "task:coding"},
            "relevance:u/c": {"type": "choice", "choice": "not_applicable"},
            "basis:u/c": {"type": "choice", "choice": "__unrelated__"},
            "relevance:u/d": {"type": "choice", "choice": "one_step_indirect"},
            "basis:u/d": {"type": "choice", "choice": "task:coding"},
        }
        decision_provider.validate_response(req8, {"answers": ans8})
        rec8 = decision.relevance_records(req8, ans8, ev)
        self.assertEqual(relevance.rank_policy8(cands, rec8), ["u/b", "u/d", "u/a"])
        rec8["u/d"]["grade"] = "direct"
        self.assertEqual(relevance.rank_policy8(cands, rec8), ["u/b", "u/d", "u/a"])
        rec8["u/a"]["grade"] = "direct"
        self.assertEqual(relevance.rank_policy8(cands, rec8), ["u/a", "u/b", "u/d"])

    def test_v03_relevance_holdout_rejects_incomplete_or_mismatched_results(self):
        exp_dir = self.root / "exp"
        relevance.write_packets(exp_dir)

        # run stops immediately on subagent_required after saving completed calls; no retries.
        calls = []

        def flaky_decide(request, host=None):
            calls.append(host)
            if len(calls) == 2:
                return {"status": "subagent_required", "reason": "jev_not_configured"}
            return _fake_relevance_reply(request)

        res = relevance.run_experiment(exp_dir, decide_fn=flaky_decide)
        self.assertEqual(res["status"], "incomplete")
        self.assertEqual(res["called"], 2)
        self.assertEqual(res["saved"], 1)
        self.assertEqual(len(res["missing"]), 29)
        self.assertEqual(calls, ["claude", "claude"])
        with self.assertRaisesRegex(r.InputError, "case set mismatch|missing"):
            relevance.score_experiment(exp_dir)
        self.assertFalse((exp_dir / "scores.json").exists())
        self.assertFalse((exp_dir / "report.md").exists())

        # Rerun through CLI fills only the 29 missing pairs.
        rerun_calls = []

        def ok_decide(request, host=None):
            rerun_calls.append(host)
            return _fake_relevance_reply(request)

        with mock.patch.object(decision_provider, "decide", side_effect=ok_decide), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(relevance.main(["run", "--dir", str(exp_dir)]), 0)
            self.assertEqual(relevance.main(["score", "--dir", str(exp_dir)]), 0)
        self.assertEqual(len(rerun_calls), 29)
        self.assertTrue((exp_dir / "scores.json").exists())
        self.assertTrue((exp_dir / "report.md").exists())

        base_packets = json.loads((exp_dir / "packets.json").read_text("utf-8"))
        base_responses = json.loads((exp_dir / "responses.json").read_text("utf-8"))
        first_cid = base_packets["case_ids"][0]

        def assert_rejected(name, mutate_packets=None, mutate_responses=None):
            d = self.root / name
            d.mkdir()
            pkts = copy.deepcopy(base_packets)
            resps = copy.deepcopy(base_responses)
            if mutate_packets:
                mutate_packets(pkts)
            if mutate_responses:
                mutate_responses(resps)
            (d / "packets.json").write_text(json.dumps(pkts), "utf-8")
            (d / "responses.json").write_text(json.dumps(resps), "utf-8")
            with self.assertRaises(r.InputError, msg=name):
                relevance.score_experiment(d)
            self.assertFalse((d / "scores.json").exists(), name)
            self.assertFalse((d / "report.md").exists(), name)

        assert_rejected("missing_policy", mutate_responses=lambda x: x["responses"][first_cid].pop("8"))
        assert_rejected("bad_digest", mutate_responses=lambda x: x["responses"][first_cid]["7"].update(
            request_digest="0" * 64))
        assert_rejected("missing_answer", mutate_responses=lambda x: x["responses"][first_cid]["8"]["answers"].pop(
            next(iter(x["responses"][first_cid]["8"]["answers"]))))
        assert_rejected("mixed_model", mutate_responses=lambda x: x["responses"][first_cid]["8"].update(
            model="other-model"))
        assert_rejected("mixed_provider", mutate_responses=lambda x: x["responses"][first_cid]["8"].update(
            provider="subagent"))
        assert_rejected("changed_input_hash", mutate_packets=lambda x: x["cases"][0].update(input_hash="f" * 64))
        assert_rejected("dup_case", mutate_packets=lambda x: x["cases"].append(copy.deepcopy(x["cases"][0])))

    def test_v04_relevance_holdout_metrics_use_case_unit_gains(self):
        idx = _synthetic_relevance_index(["u/a", "u/b", "u/c"])
        cases = [
            {"id": "c1", "summary": "Write parser", "prompt": "Write a parser in Python.", "context_files": [],
             "labeled": True, "facets_required": ["task:coding"],
             "units": {"u/a": 2, "u/b": 1, "u/missing_gold": 2}},
            {"id": "c2", "summary": "Refactor CLI", "prompt": "Refactor CLI options.", "context_files": [],
             "labeled": True, "facets_required": ["task:coding"],
             "units": {"u/b": 2}},
        ]
        exp_dir = self.root / "metrics"
        packets = relevance.write_packets(exp_dir, cases=cases, index=idx)
        by_digest = {
            c["requests"][pol]["request_digest"]: (c["id"], pol)
            for c in packets["cases"]
            for pol in relevance.POLICIES
        }

        scripted = {
            ("c1", "7"): ({
                "relevance:u/a": {"type": "noul", "noul": 0.9},
                "basis:u/a": {"type": "choice", "choice": "task:coding"},
                "relevance:u/b": {"type": "noul", "noul": 0.85},
                "basis:u/b": {"type": "choice", "choice": "__supporting__"},
                "relevance:u/c": {"type": "noul", "noul": 0.2},
                "basis:u/c": {"type": "choice", "choice": "__unrelated__"},
            }, 100, 10),
            ("c1", "8"): ({
                "relevance:u/a": {"type": "choice", "choice": "direct"},
                "basis:u/a": {"type": "choice", "choice": "task:coding"},
                "relevance:u/b": {"type": "choice", "choice": "one_step_indirect"},
                "basis:u/b": {"type": "choice", "choice": "__supporting__"},
                "relevance:u/c": {"type": "choice", "choice": "not_applicable"},
                "basis:u/c": {"type": "choice", "choice": "__unrelated__"},
            }, 120, 15),
            ("c2", "7"): ({
                "relevance:u/a": {"type": "noul", "noul": 0.8},
                "basis:u/a": {"type": "choice", "choice": "task:coding"},
                "relevance:u/b": {"type": "noul", "noul": 0.7},
                "basis:u/b": {"type": "choice", "choice": "task:coding"},
                "relevance:u/c": {"type": "noul", "noul": 0.1},
                "basis:u/c": {"type": "choice", "choice": "__unrelated__"},
            }, 90, 8),
            ("c2", "8"): ({
                "relevance:u/a": {"type": "choice", "choice": "not_applicable"},
                "basis:u/a": {"type": "choice", "choice": "__unrelated__"},
                "relevance:u/b": {"type": "choice", "choice": "two_steps_indirect"},
                "basis:u/b": {"type": "choice", "choice": "task:coding"},
                "relevance:u/c": {"type": "choice", "choice": "not_applicable"},
                "basis:u/c": {"type": "choice", "choice": "__unrelated__"},
            }, 110, 12),
        }

        def fake_decide(request, host=None):
            cid, pol = by_digest[r.canonical_hash(request)]
            answers, in_tok, out_tok = scripted[(cid, pol)]
            return {"status": "ok", "provider": "jev", "model": "jev-fake", "answers": answers,
                    "usage": {"input_tokens": in_tok, "output_tokens": out_tok}}

        res = relevance.run_experiment(exp_dir, decide_fn=fake_decide)
        self.assertEqual(res["status"], "ok")
        scores = relevance.score_experiment(exp_dir, cases=cases, index=idx)

        s7, s8, diff = scores["summary"]["7"], scores["summary"]["8"], scores["summary"]["difference"]
        self.assertEqual(s7["cases_complete"], 2)
        self.assertEqual(s7["calls"], 2)
        self.assertAlmostEqual(s7["mean_retained_units"], 1.0)
        self.assertAlmostEqual(s7["p_at_12"], 0.5)
        self.assertAlmostEqual(s7["r_at_12_within_candidates"], 0.25)
        self.assertAlmostEqual(s7["gain2_r_at_12"], 0.5)
        c1_p7_ndcg = 3.0 / (3.0 + 1.0 / math.log2(3))
        self.assertAlmostEqual(s7["ndcg_at_12"], c1_p7_ndcg / 2.0)
        self.assertAlmostEqual(s7["full_gold_recall"], (1.0 / 3.0) / 2.0)
        self.assertEqual(s7["input_tokens"], 190)
        self.assertEqual(s7["output_tokens"], 18)

        self.assertAlmostEqual(s8["mean_retained_units"], 1.5)
        self.assertAlmostEqual(s8["p_at_12"], 1.0)
        self.assertAlmostEqual(s8["r_at_12_within_candidates"], 1.0)
        self.assertAlmostEqual(s8["gain2_r_at_12"], 1.0)
        self.assertAlmostEqual(s8["ndcg_at_12"], 1.0)
        self.assertAlmostEqual(s8["full_gold_recall"], (2.0 / 3.0 + 1.0) / 2.0)
        self.assertEqual(s8["input_tokens"], 230)
        self.assertEqual(s8["output_tokens"], 27)

        self.assertAlmostEqual(diff["mean_retained_units"], 0.5)
        self.assertAlmostEqual(diff["r_at_12_within_candidates"], 0.75)
        self.assertEqual(diff["input_tokens"], 40)
        self.assertEqual(diff["output_tokens"], 9)

        self.assertEqual(scores["grade_by_gold_gain"], {
            "direct": {"0": 0, "1": 0, "2": 1},
            "one_step_indirect": {"0": 0, "1": 1, "2": 0},
            "two_steps_indirect": {"0": 0, "1": 0, "2": 1},
            "not_applicable": {"0": 3, "1": 0, "2": 0},
        })
        self.assertEqual(scores["missing_gold_units"], {"c1": {"u/missing_gold": 2}})
        self.assertEqual(scores["failures"], [])

        report = (exp_dir / "report.md").read_text("utf-8")
        self.assertIn(relevance.DISCLAIMER, report)
        self.assertIn(
            "| Policy | Cases complete | Calls | Mean retained units | P@12 | R@12 within candidates "
            "| Gain-2 R@12 | nDCG@12 | Full-gold recall | Input tokens | Output tokens |",
            report,
        )
        self.assertIn("| Policy 7: cutoff + basis |", report)
        self.assertIn("| Policy 8: directness |", report)
        self.assertIn("| Difference |", report)
        self.assertIn("`u/missing_gold` (gain 2)", report)
        self.assertIn("## Failures (0)", report)


def _parent_index(units):
    """Synthetic index: webdev_html/repo_coding → coding, vision_ocr → vision; units = {uid: facets}."""
    facet = lambda **kw: {"desc": "d", "detect": "self", "evidence": "official", **kw}
    idx = {"schema_version": evidence.INDEX_SCHEMA_VERSION, "wiki_hash": "0" * 64,
           "facets": {"task": {"general": facet(detect="rule:always"), "coding": facet(), "math": facet(),
                               "vision": facet(), "webdev_html": facet(parent="coding"),
                               "repo_coding": facet(parent="coding"), "vision_ocr": facet(parent="vision")},
                      "lang": {"ko": facet()}},
           "units": {uid: {"desc": uid, "metric": "m", "status": "current", "adoption": "active",
                           "page": "p.md", "facets": f} for uid, f in units.items()},
           "postings": {}}
    for uid, f in sorted(units.items()):
        for axis, values in f.items():
            for value in values:
                idx["postings"].setdefault(f"{axis}:{value}", []).append(uid)
    evidence._validate_index(idx)
    return idx


def _parent_build(index, facets, max_units=None):
    t = {"task_id": "t", "round": 1, "summary": "s", "prompt": "p", "context_files": [], "facets": facets}
    return evidence.build(t, {"profile": []}, None, [], index, NOW, max_units)


class ParentFallback(unittest.TestCase):
    def test_v05_parent_fallback_survives_task_filter(self):
        idx = _parent_index({"c1": {"task": ["coding"]}, "v1": {"task": ["vision"]}})
        res = _parent_build(idx, {"task": ["webdev_html"]})
        self.assertEqual([u["id"] for u in res["units"]], ["c1"])
        self.assertEqual(res["units"][0]["fallback"], [{"child": "webdev_html", "parent": "coding"}])
        self.assertEqual(res["units"][0]["matched_facets"], ["task:coding"])
        self.assertNotIn("task:coding", {f"{f['axis']}:{f['value']}" for f in res["facets"]})
        # Without a parent the same request still filters other task types out.
        del idx["facets"]["task"]["webdev_html"]["parent"]
        self.assertEqual(_parent_build(idx, {"task": ["webdev_html"]})["units"], [])

    def test_v06_exact_child_match_suppresses_its_fallback(self):
        idx = _parent_index({"w1": {"task": ["webdev_html", "coding"]}, "c1": {"task": ["coding"]}})
        # webdev_html has a posting (no profile scores at all): no fallback for it.
        res = _parent_build(idx, {"task": ["webdev_html"]})
        self.assertEqual([u["id"] for u in res["units"]], ["w1"])
        self.assertNotIn("fallback", res["units"][0])
        # repo_coding falls back; w1 is reached exactly and through fallback but counts once, as exact.
        res = _parent_build(idx, {"task": ["webdev_html", "repo_coding"]})
        self.assertEqual([u["id"] for u in res["units"]], ["w1", "c1"])
        self.assertNotIn("fallback", res["units"][0])
        self.assertEqual(res["units"][1]["fallback"], [{"child": "repo_coding", "parent": "coding"}])

    def test_v07_multifacet_fallback_deduplicates_and_orders_units(self):
        idx = _parent_index({"c1": {"task": ["coding"]}, "c2": {"task": ["coding"], "lang": ["ko"]},
                             "v1": {"task": ["vision"]}, "m1": {"task": ["math"]}, "g1": {"task": ["general"]}})
        facets = {"task": ["webdev_html", "repo_coding", "vision_ocr", "math"], "lang": ["ko"]}
        res = _parent_build(idx, facets)
        self.assertEqual([u["id"] for u in res["units"]], ["m1", "c2", "c1", "v1"])
        self.assertEqual(res["withheld_units"], ["g1"])
        by_id = {u["id"]: u for u in res["units"]}
        self.assertEqual(by_id["c1"]["fallback"], [{"child": "repo_coding", "parent": "coding"},
                                                   {"child": "webdev_html", "parent": "coding"}])
        self.assertEqual(by_id["c1"]["matched_facets"], ["task:coding"])
        self.assertEqual(by_id["v1"]["fallback"], [{"child": "vision_ocr", "parent": "vision"}])
        capped = _parent_build(idx, facets, max_units=2)
        self.assertEqual(([u["id"] for u in capped["units"]], capped["omitted_units"]), (["m1", "c2"], 2))
        self.assertIn("fallback=repo_coding->coding", evidence.table(capped))
        self.assertIn("exact matches before parent fallback", evidence.table(capped))

    def test_v08_gold_index_preserves_parent_metadata(self):
        from bench_router import wiki
        idx = wiki.compile_wiki(cli.WIKI_VAULT)
        gold = relevance.retrieval.gold_index(idx)
        evidence._validate_index(gold)
        self.assertEqual(gold["facets"], idx["facets"])
        parents = {v: f["parent"] for v, f in gold["facets"]["task"].items() if "parent" in f}
        self.assertEqual(parents, {**dict.fromkeys(["webdev_html", "webdev_react", "repo_coding", "image_to_webdev"], "coding"),
                                   **dict.fromkeys(["vision_ocr", "vision_diagram", "vision_homework", "gui_grounding"], "vision")})


class GradeCalibration(unittest.TestCase):
    def test_v09_calibration_rules_score_gradable_pairs(self):
        from eval import relevance_calibration as cal
        packets = [{"id": "c", "request": {"state": {"suites": {"s": {
            "u/a": {"facets": {"task": ["coding"]}}, "u/b": {"facets": {"task": ["coding"]}},
            "u/z": {"facets": {"task": ["coding"]}}, "u/sig": {"facets": {"agent_signal": ["overall"]}}}}}}}]
        answers = {"c": {**{f"relevance:{u}": {"choice": g} for u, g in
                            (("u/a", "direct"), ("u/b", "not_applicable"), ("u/z", "direct"), ("u/sig", "direct"))},
                         **{f"basis:{u}": {"choice": b} for u, b in
                            (("u/a", "task:coding"), ("u/b", "task:coding"), ("u/z", "__supporting__"), ("u/sig", "x"))}}}
        rows = cal.pairs(packets, answers, {"c": {"u/a": 2, "u/b": 1, "u/sig": 1}})
        self.assertEqual(sorted(rows), [(0, "direct", "__supporting__"), (1, "not_applicable", "task:coding"),
                                        (2, "direct", "task:coding")])  # agent-signal unit is never graded
        rules = cal.score_rows(rows)["rules"]
        self.assertEqual((rules["policy8"]["kept"], rules["policy8"]["recall"]), (2, 0.5))
        self.assertEqual((rules["grade_or_basis"]["kept"], rules["grade_or_basis"]["recall"]), (3, 1.0))
        self.assertEqual(rules["basis_only"]["gain0_rejected"], "1/1")

    def test_v10_weighted_kappa(self):
        from eval import relevance_calibration as cal
        self.assertEqual(cal.weighted_kappa([0, 1, 2, 2], [0, 1, 2, 2]), 1.0)
        self.assertEqual(cal.weighted_kappa([0, 0, 2, 2], [0, 2, 0, 2]), 0.0)  # chance level
        self.assertEqual(cal.weighted_kappa([0, 1, 2, 2], [0, 1, 2, 1]), 0.714)


if __name__ == "__main__":
    unittest.main()
