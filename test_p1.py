"""P1 검증 V11–V18 (06 문서). source 응답은 합성 fixture, 네트워크 없음.
실행: python3 -m unittest -v test_p1"""
import contextlib
import hashlib
import http.client
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from bench_router import data as d
from bench_router import routing as r
from test_p0 import MAPPING, config, profile

NOW = datetime(2026, 10, 12, tzinfo=timezone.utc)
ENV = {d.AA_KEY_ENV: "SECRET-KEY-XYZ"}


def aa_pages(dup=False):
    p1 = {"tier": "free", "intelligence_index_version": 4.1,
          "pagination": {"page": 1, "page_size": 2, "total_pages": 2, "has_more": True},
          "data": [{"slug": "m-a", "evaluations": {"artificial_analysis_intelligence_index": 50,
                                                   "artificial_analysis_coding_index": 40}},
                   {"slug": "m-b", "evaluations": {"artificial_analysis_intelligence_index": 30,
                                                   "artificial_analysis_coding_index": None}}]}
    p2 = {"tier": "free", "intelligence_index_version": 4.1,
          "pagination": {"page": 2, "page_size": 2, "total_pages": 2, "has_more": False},
          "data": [{"slug": "m-a" if dup else "m-c",
                    "evaluations": {"artificial_analysis_intelligence_index": 40,
                                    "artificial_analysis_coding_index": 60}}]}
    return [p1, p2]


class FakeHTTP:
    def __init__(self, pages=None, fail_page=None):
        self.pages, self.fail_page, self.calls = pages or aa_pages(), fail_page, []

    def __call__(self, url, headers, budget=None):
        self.calls.append(url)
        if budget is not None:  # http_get_json 계약: 요청마다 budget 소비
            budget["used"] += 1
        if url.startswith(d.AA_URL):
            assert headers == {"x-api-key": ENV[d.AA_KEY_ENV]}
            page = int(urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["page"][0])
            if page == self.fail_page:
                raise d.SourceError("HTTP 503")
            return self.pages[page - 1]
        if url == d.ARENA_REVISION_URL:
            return {"sha": "rev1", "siblings": [{"rfilename": f"{s}/latest-00000-of-00001.parquet"} for s in
                                                ("text_style_control", "webdev", "document_style_control", "vision_style_control", "agent")]}
        return [{"model_name": f"arena-{i}", "rating": 1000 + i, "category": c, "leaderboard_publish_date": "2026-10-08T00:00:00"}
                for c in ("overall", "math") for i in range(150)]


def tb_import(**kw):
    doc = {"schema_version": "1.0", "evidence_id": "terminal_exact", "source_url": "https://www.tbench.ai/",
           "attribution": "Terminal-Bench", "published_at": "2026-10-01",
           "benchmark": {"suite": "terminal-bench", "version": "4.0", "subset": "core", "metric": "resolved_rate",
                         "direction": "higher", "variant": "default", "dataset_revision": "v4.0.0",
                         "evaluation_harness": "terminal-bench-official", "aggregation": "pass@1_mean_5"},
           "rows": [{"model_id": "model-a", "harness_id": "codex-cli", "reasoning_effort": "high", "raw": 0.6},
                    {"model_id": "model-z", "harness_id": "codex-cli", "reasoning_effort": "high", "raw": 0.4}]}
    doc.update(kw)
    return doc


class P1(unittest.TestCase):
    def setUp(self):
        self.cache = Path(self.enterContext(tempfile.TemporaryDirectory()))
        # Network is forbidden in tests. Individual HTTP tests replace this stub with their response fixture.
        self.enterContext(mock.patch("urllib.request.urlopen", side_effect=AssertionError("network disabled in tests")))
        self.enterContext(mock.patch.object(d.sys, "stderr", io.StringIO()))
        self.ps = [profile("a", model_id="model-a", reasoning_effort="high"), profile("dflt")]
        self.cfg = config(self.ps)
        self.aliases = {"aa": {"m-a": "model-a"}}

    def refresh(self, http=None, now=NOW, **kw):
        return d.refresh(self.cache, self.cfg, MAPPING, self.aliases, now, get_json=http or FakeHTTP(), env=ENV,
                         **{"only": "aa", **kw})

    def snap(self):
        return json.loads((self.cache / "snapshot.json").read_text("utf-8"))

    def db_count(self, table):
        db = d.open_db(self.cache / "bench-router.db")
        try:
            return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        finally:
            db.close()

    def test_v11_aa_pagination(self):
        http = FakeHTTP()
        res = self.refresh(http)
        self.assertEqual((res["status"], res["sources"]["aa"]["result"], len(http.calls)), ("ok", "updated", 2))
        ev = self.snap()["profiles"]["a"]["evidence"]
        self.assertEqual(ev["aa_intelligence"]["normalized"], 1.0)  # 50 > 40(page2) > 30
        self.assertEqual(ev["aa_coding"]["normalized"], 0.0)        # 40 < 60(page2); null은 모집단 제외
        self.assertEqual(ev["aa_coding"]["cohort_id"], "aa:artificial_analysis_coding_index:v4.1")
        self.assertIsNone(ev["aa_coding"]["conditions"]["agent_scaffold"])
        self.assertEqual(self.snap()["unmatched"]["aa"], ["m-b", "m-c"])

    def test_v277_non_finite_arena_rating_fails_the_source(self):
        self.aliases = {"arena": {"arena-149": "model-a"}}
        class Inf(FakeHTTP):
            def __call__(self, url, headers, budget=None):
                out = super().__call__(url, headers, budget)
                return [{**x, "rating": float("inf")} if x.get("model_name") == "arena-149" else x
                        for x in out] if isinstance(out, list) else out
        res = self.refresh(Inf(), only="arena")
        self.assertEqual(res["sources"]["arena"]["result"], "failed")
        self.assertNotIn("Infinity", (self.cache / "snapshot.json").read_text("utf-8"))
        with self.assertRaisesRegex(r.InputError, "not published"):  # and nothing non-finite is ever written as a snapshot
            d.publish(self.cache, {"snapshot_id": "x", "bad": float("nan")}, NOW)

    def test_v11_arena_paging_and_schema(self):
        self.aliases = {"arena": {"arena-149": "model-a"}}
        http = FakeHTTP()
        res = self.refresh(http, only="arena")
        self.assertEqual(res["sources"]["arena"]["requests"], 1 + 4)  # revision + config별 parquet 1개(text는 overall/math 공유)
        self.assertTrue(all("/resolve/rev1/" in u for u in http.calls[1:]))  # 파일은 기록한 revision에 고정
        ev = self.snap()["profiles"]["a"]["evidence"]
        self.assertEqual(sorted(ev), sorted(d.ARENA_COHORTS))
        self.assertEqual((ev["arena_text_math"]["normalized"], ev["arena_text_math"]["published_at"]), (1.0, "2026-10-08"))
        self.assertEqual(ev["arena_text_math"]["conditions"]["dataset_revision"], "rev1")
        self.assertEqual(self.snap()["sources"]["arena"]["source_revision"], "rev1")
        bad = {"revision": "x", "cohorts": {e: [{"model_name": "m", "rating": 1, "leaderboard_publish_date": "2026-01-01"},
                                                {"model_name": "n", "rating": 2, "leaderboard_publish_date": "2026-10-08"}]
                                            for e in d.ARENA_COHORTS}}
        with self.assertRaisesRegex(d.SourceError, "publish date"):
            d.parse_arena(bad)
        dup = {"revision": "x", "cohorts": {e: [{"model_name": "m", "rating": r_, "rank": k, "leaderboard_publish_date": "2026-10-08"}
                                                for k, r_ in ((1, 9), (2, 5), (3, 7))] for e in d.ARENA_COHORTS}}
        for row in dup["cohorts"]["arena_webdev"]:
            row["model_name"] = "dup" if row["rank"] < 3 else "solo"
        names = {o["source_model"] for o in d.parse_arena(dup) if o["evidence_id"] == "arena_webdev"}
        self.assertEqual(names, {"dup#rank=1", "dup#rank=2", "solo"})  # 실측 중복: 모집단 유지, 이름 매칭 차단

    def test_v12_partial_failure_keeps_last_good(self):
        self.refresh()
        before = self.snap()["sources"]["aa"]["snapshot"]
        for http in (FakeHTTP(fail_page=2), FakeHTTP(pages=aa_pages(dup=True))):
            res = self.refresh(http, force=True)
            self.assertEqual(res["status"], "failed")
            self.assertTrue(res["sources"]["aa"]["last_good_kept"])
            self.assertEqual(self.snap()["sources"]["aa"]["snapshot"], before)
            self.assertIn("aa_intelligence", self.snap()["profiles"]["a"]["evidence"])
        self.assertEqual(self.db_count("snapshots"), 1)
        st = d.status(self.cache, NOW)
        self.assertEqual(st["sources"]["aa"]["failure_count"], 2)

    def test_v13_same_payload_is_noop(self):
        self.refresh()
        later = NOW + timedelta(hours=30)
        res = self.refresh(now=later)
        self.assertEqual(res["sources"]["aa"]["result"], "unchanged")
        self.assertEqual((self.db_count("snapshots"), self.db_count("observations")), (1, 6))
        self.assertEqual(self.snap()["sources"]["aa"]["last_success_at"], later.isoformat(timespec="seconds"))

    def test_v14_http_errors_bounded_and_secret_free(self):
        def raiser(code):
            return urllib.error.HTTPError("u", code, "x", {"Retry-After": "60"}, io.BytesIO(b""))
        for code, calls in ((401, 1), (403, 1), (429, 1), (503, 3)):
            with mock.patch("urllib.request.urlopen", side_effect=raiser(code)) as m, mock.patch("time.sleep"):
                with self.assertRaises(d.SourceError) as cm:
                    d.http_get_json(d.AA_URL, {"x-api-key": "SECRET-KEY-XYZ"})
                self.assertEqual(m.call_count, calls, code)
                self.assertNotIn("SECRET", str(cm.exception))
        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError()) as m, mock.patch("time.sleep"):
            with self.assertRaises(d.SourceError):
                d.http_get_json(d.AA_URL)
            self.assertEqual(m.call_count, 3)
        budget = {"used": 0, "max": 1}
        with mock.patch("urllib.request.urlopen", side_effect=raiser(503)), mock.patch("time.sleep"):
            with self.assertRaisesRegex(d.SourceError, "budget"):
                d.http_get_json(d.AA_URL, budget=budget)
        # 전체 시간 상한: 느린 서버에서 재시도가 이어져도 마감 후에는 요청하지 않음
        clock = [0.0]
        def slow(req, timeout):
            self.assertLessEqual(timeout, 10 - clock[0] + 1e-9)  # 요청별 timeout도 남은 시간으로 축소
            clock[0] += timeout
            raise TimeoutError()
        budget = {"used": 0, "max": 100, "max_seconds": 10, "deadline": 10.0}
        with mock.patch("urllib.request.urlopen", side_effect=slow) as m,                 mock.patch("time.monotonic", side_effect=lambda: clock[0]),                 mock.patch("time.sleep", side_effect=lambda s: clock.__setitem__(0, clock[0] + s)):
            with self.assertRaisesRegex(d.SourceError, "deadline exceeded"):
                for _ in range(5):
                    d.http_get_json(d.AA_URL, budget=budget)
            self.assertEqual(m.call_count, 1)  # 첫 요청이 10초 전부 사용 → 재시도 없이 종료
        res = d.refresh(self.cache, self.cfg, MAPPING, self.aliases, NOW, only="aa", get_json=FakeHTTP(), env={})
        self.assertIn("not set", res["sources"]["aa"]["error"])
        self.assertNotIn("SECRET", json.dumps(self.refresh(FakeHTTP(fail_page=1), force=True)))

    def test_v201_truncated_chunk_fails_one_source_and_retries(self):
        arena = FakeHTTP()

        def truncated_response(req, timeout):
            sock = mock.Mock()
            sock.makefile.return_value = io.BytesIO(
                b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n8\r\nabc"
            )
            response = http.client.HTTPResponse(sock)
            response.begin()
            return response

        def get_json(url, headers, budget):
            if url.startswith(d.AA_URL):
                return d.http_get_json(url, headers, budget)
            return arena(url, headers, budget)

        with mock.patch.object(d, "AUTO_SOURCES", ["aa", "arena"]), \
                mock.patch("urllib.request.urlopen", side_effect=truncated_response) as urlopen, \
                mock.patch.object(d.time, "sleep"):
            res = self.refresh(get_json, only=None)

        self.assertEqual(res["status"], "partial_failure")
        self.assertEqual(res["sources"]["aa"]["result"], "failed")
        self.assertIn("IncompleteRead", res["sources"]["aa"]["error"])
        self.assertEqual(urlopen.call_count, d.HTTP_RETRIES + 1)
        self.assertEqual(res["sources"]["aa"]["requests"], urlopen.call_count)
        self.assertEqual(res["sources"]["arena"]["result"], "updated")
        status = d.status(self.cache, NOW)
        self.assertEqual(status["snapshot"]["snapshot_id"], res["snapshot_id"])
        self.assertEqual(status["sources"]["aa"]["failure_count"], 1)
        self.assertEqual(status["sources"]["aa"]["refresh_result"], "failed")

    def test_v202_unserializable_payload_keeps_last_good_and_continues(self):
        before = self.refresh()["sources"]["aa"]["snapshot"]
        for extra in (object(), "\ud800"):
            with self.subTest(extra=extra):
                pages = aa_pages()
                pages[0]["unused"] = extra
                with mock.patch.object(d, "AUTO_SOURCES", ["aa", "arena"]):
                    res = self.refresh(FakeHTTP(pages=pages), only=None, force=True)

                self.assertEqual(res["status"], "partial_failure")
                self.assertEqual(res["sources"]["aa"]["result"], "failed")
                self.assertTrue(res["sources"]["aa"]["last_good_kept"])
                self.assertIn(res["sources"]["arena"]["result"], ("updated", "unchanged"))
                self.assertEqual(self.snap()["sources"]["aa"]["snapshot"], before)

    def test_v203_invalid_optional_arena_units_are_skipped(self):
        base = FakeHTTP()

        def get_json(url, headers, budget):
            rows = base(url, headers, budget)
            if "/agent/latest-" in url:
                valid = rows[0]
                return [
                    {**valid, "category": "bad_date", "leaderboard_publish_date": "2026-02-30"},
                    {**valid, "category": "bad_row"},
                    {**valid, "category": "bad_row", "model_name": "broken", "rating": None},
                ]
            return rows

        units = {f"arena:agent/{category}": {"adoption": "active"}
                 for category in ("missing", "bad_date", "bad_row")}
        res = self.refresh(get_json, only="arena", index={"units": units})
        self.assertEqual(res["status"], "partial_failure")
        arena = res["sources"]["arena"]
        self.assertEqual(arena["result"], "updated")
        self.assertEqual(set(arena["skipped_units"]), set(units))
        self.assertIn("no rows", arena["skipped_units"]["arena:agent/missing"])
        self.assertIn("publish date", arena["skipped_units"]["arena:agent/bad_date"])
        self.assertIn("invalid row", arena["skipped_units"]["arena:agent/bad_row"])
        with contextlib.closing(d.open_db(self.cache / "bench-router.db")) as db:
            evidence_ids = {row[0] for row in db.execute("SELECT DISTINCT evidence_id FROM observations")}
        self.assertEqual(evidence_ids, set(d.ARENA_COHORTS))
        self.assertEqual(d.status(self.cache, NOW)["sources"]["arena"]["last_success_at"], NOW.isoformat())
        fresh = self.refresh(mock.Mock(side_effect=AssertionError("unexpected request")),
                             only="arena", index={"units": units})
        self.assertEqual(fresh["sources"]["arena"]["result"], "skipped_fresh")

    def test_v204_invalid_legacy_arena_cohort_keeps_last_good(self):
        base = FakeHTTP()
        before = self.refresh(base, only="arena")["sources"]["arena"]["snapshot"]

        def get_json(url, headers, budget):
            rows = base(url, headers, budget)
            return [] if "/webdev/latest-" in url else rows

        res = self.refresh(get_json, only="arena", force=True)
        self.assertEqual(res["status"], "failed")
        self.assertEqual(res["sources"]["arena"]["result"], "failed")
        self.assertIn("webdev/overall: no rows", res["sources"]["arena"]["error"])
        self.assertTrue(res["sources"]["arena"]["last_good_kept"])
        self.assertEqual(self.snap()["sources"]["arena"]["snapshot"], before)

    def test_v15_lock_and_atomic_publish(self):
        with d.refresh_lock(self.cache):
            with self.assertRaises(d.LockBusy):
                self.refresh()
            child = subprocess.run([sys.executable, "-c",
                                    "import sys\nfrom bench_router import data as d\n"
                                    "try:\n with d.refresh_lock(sys.argv[1]): print('acquired')\n"
                                    "except d.LockBusy: print('busy')",
                                    str(self.cache)], capture_output=True, text=True, check=True)
            self.assertEqual(child.stdout.strip(), "busy")
        self.refresh()
        first = self.snap()["snapshot_id"]
        self.refresh(force=True, now=NOW + timedelta(hours=1))
        self.assertEqual(json.loads((self.cache / "snapshot.last-good.json").read_text())["snapshot_id"], first)
        (self.cache / "snapshot.json").write_text('{"truncated": ', "utf-8")  # 손상 → route는 last-good
        snap, warnings = r.load_snapshot(self.cache)
        self.assertEqual(snap["snapshot_id"], first)
        self.assertEqual([w["code"] for w in warnings], ["snapshot_unusable", "snapshot_last_good"])
        self.assertEqual(list(self.cache.glob(".*.tmp")), [])

    @unittest.skipUnless(os.name == "nt", "Windows file sharing")
    def test_v15_reader_does_not_break_atomic_publish(self):
        path = self.cache / "snapshot.json"
        path.write_bytes(b"old")
        started = threading.Event()
        errors = []

        def write():
            started.set()
            try:
                r.atomic_write(path, b"new")
            except OSError as e:
                errors.append(e)

        with path.open("rb"):
            worker = threading.Thread(target=write)
            worker.start()
            self.assertTrue(started.wait(1))
            worker.join(0.1)
            self.assertTrue(worker.is_alive())
        worker.join(2)
        self.assertFalse(worker.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(path.read_bytes(), b"new")
        self.assertEqual(list(self.cache.glob(".*.tmp")), [])

    def test_v16_ttl_skip(self):
        self.refresh()
        http = FakeHTTP()
        res = self.refresh(http, now=NOW + timedelta(hours=1))
        self.assertEqual((res["sources"]["aa"]["result"], len(http.calls)), ("skipped_fresh", 0))
        st = d.status(self.cache, NOW + timedelta(hours=200))
        self.assertTrue(st["sources"]["aa"]["too_stale"])

    def test_v17_route_has_no_network_path(self):
        code = ("import sys; from bench_router import cli, routing; "
                "print(any(m in sys.modules for m in ('urllib.request', 'bench_router.data', 'http.client')))")
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=Path(__file__).parent)
        self.assertEqual(out.stdout.strip(), "False", out.stderr)
        snap, _ = r.load_snapshot(self.cache)  # 캐시 없음 → None, 이후 route는 constrained default (test_p0)
        self.assertIsNone(snap)

    def test_v18_alias_and_version_cohorts(self):
        self.refresh()
        self.assertNotIn("aa_intelligence", self.snap()["profiles"]["dflt"]["evidence"])  # alias 없음 → 미매칭
        with self.assertRaisesRegex(r.InputError, "4.0"):
            d.validate_import(tb_import(benchmark={**tb_import()["benchmark"], "version": "2.0"}), "tb")
        with self.assertRaises(r.InputError):
            d.validate_import(tb_import(published_at=None), "tb")  # 날짜 없는 수동 데이터 거부
        with self.assertRaises(r.InputError):
            d.validate_import(tb_import(), "swe")
        d.refresh(self.cache, self.cfg, MAPPING, self.aliases, NOW, only="tb",
                  import_doc=d.validate_import(tb_import(), "tb"), env=ENV)
        ev = self.snap()["profiles"]["a"]["evidence"]["terminal_exact"]
        self.assertEqual((ev["scope"], ev["normalized"]), ("exact_profile", 1.0))
        self.assertEqual((ev["conditions"]["agent_scaffold"], ev["conditions"]["aggregation"]),
                         ("codex-cli", "pass@1_mean_5"))
        # effort unknown 프로필은 exact 매칭 안 됨
        self.cfg = config([profile("a", model_id="model-a"), profile("dflt")])
        self.refresh(force=True, now=NOW + timedelta(minutes=1))
        self.assertNotIn("terminal_exact", self.snap()["profiles"]["a"]["evidence"])

    def test_v18_terminal_public_rows_are_model_proxies(self):
        payload = {"leaderboard": {"name": "4-0-0", "id": "board"}, "rows": [{
            "metadata": {"model_display": {"label": "GPT-6 Astra"}, "agent_display": {"label": "Codex"},
                         "reasoning_effort": "xhigh", "date": "2026-09-03"},
            "metrics": {"accuracy": 57.88}, "n_trials": 330, "updated_at": "2026-09-10T21:58:00+00:00"}]}
        row = d.parse_tb_auto(payload)[0]
        self.assertEqual((row["evidence_id"], row["scope"], row["raw"], row["reasoning_effort"]),
                         ("terminal_proxy", "model_proxy", .5788, "xhigh"))
        self.assertEqual((row["conditions"]["agent_scaffold"], row["conditions"]["n_trials"]), ("Codex", 330))
        for bad in ({**payload, "leaderboard": {"name": "2-0-0"}},
                    {**payload, "rows": [{**payload["rows"][0], "metrics": {"accuracy": 101}}]}):
            with self.subTest(bad=bad), self.assertRaises(d.SourceError):
                d.parse_tb_auto(bad)

    def test_v18_terminal_public_refresh_publishes_proxy_without_exact_claim(self):
        row = {"metadata": {"model_display": {"label": "Model A"}, "agent_display": {"label": "Codex"},
                            "reasoning_effort": "high", "date": "2026-09-03"},
               "metrics": {"accuracy": 60}, "n_trials": 330, "updated_at": "2026-09-10T21:58:00+00:00"}
        data = {"leaderboard": {"name": "4-0-0", "id": "board", "updated_at": "2026-09-10T21:58:00+00:00"}, "rows": [row]}
        tree = [None, None, None, {"state": {"queries": [{"state": {"data": data}}]}}]
        html = "<script>self.__next_f.push(" + json.dumps([1, "1:" + json.dumps(tree)]) + ")</script>"
        with mock.patch.object(d, "http_get_text", return_value=html):
            result = d.refresh(self.cache, self.cfg, MAPPING, {"tb_auto": {"Model A": "model-a"}}, NOW, only="tb_auto")
        self.assertEqual(result["sources"]["tb_auto"]["result"], "updated")
        cell = self.snap()["profiles"]["a"]["evidence"]["terminal_proxy"]
        self.assertEqual((cell["scope"], cell["raw"], cell["conditions"]["agent_scaffold"]), ("model_proxy", .6, "Codex"))
        self.assertNotIn("terminal_exact", self.snap()["profiles"]["a"]["evidence"])

    def test_v18_terminal_streamed_records_keep_all_efforts_and_reject_protocol_changes(self):
        from copy import deepcopy
        row = {"metadata": {"model_display": {"label": "Fable 5.1", "url": "https://www.anthropic.com/news/claude-fable-5-mythos-5"},
                            "agent_display": {"label": "Claude Code"}, "reasoning_effort": "high"},
               "metrics": {"accuracy": 0, "n_trials": 330}, "n_trials": 330}
        payload = {"leaderboard": {"id": "board", "name": "4-0-0", "dataset_version_ids": ["dataset-4"]}, "rows": [row]}
        for effort in ("low", "medium", "xhigh", "max"):
            next_row = deepcopy(row)
            next_row["metadata"]["reasoning_effort"] = effort
            payload["rows"].append(next_row)
        tree = [None, None, None, {"state": {"queries": [{"state": {"data": {"other": True}}}, {"state": {"data": payload}}]}}]
        record = "1:" + json.dumps(tree) + "\n"
        parts = [record[:100], record[100:1000], record[1000:]]
        html = "".join("<script>self.__next_f.push(" + json.dumps([1, part]) + ")</script>" for part in parts)
        fetched, _, _ = d.fetch_tb_auto(lambda *args: html, {})
        observations = d.parse_tb_auto(fetched)
        self.assertEqual(len(observations), 5)
        self.assertEqual(observations[0]["raw"], 0)
        self.assertEqual(d.model_key(observations[0]["source_model"])[0], "claude-fable-5-1")
        self.assertEqual(observations[0]["conditions"]["dataset_revision"], "dataset-4")
        # a pending query streams its board as a record of its own (tbench.ai since 2026-12)
        pending = [None, None, None, {"state": {"queries": [{"state": {"data": "$undefined"}, "promise": "$@27"}]}}, "reasoning_effort"]
        streamed = "1c:" + json.dumps(pending) + "\n27:" + json.dumps(payload) + "\n"
        html = "<script>self.__next_f.push(" + json.dumps([1, streamed]) + ")</script>"
        self.assertEqual(d.fetch_tb_auto(lambda *args: html, {})[0], payload)
        for host, model in (("platform.claude.com", "claude-fable-5-1"), ("docs.anthropic.com", "claude-fable-5-1"),
                            ("notclaude.com", "fable-5-1")):
            linked = deepcopy(payload)
            linked["rows"][0]["metadata"]["model_display"]["url"] = f"https://{host}/models"
            self.assertEqual(d.model_key(d.parse_tb_auto(linked)[0]["source_model"])[0], model)
        other_agent = deepcopy(payload)
        other_agent["rows"] = [deepcopy(row)]
        other_agent["rows"][0]["metadata"]["agent_display"]["label"] = "different agent"
        self.assertNotEqual(d.parse_tb_auto(other_agent)[0]["cohort_id"], observations[0]["cohort_id"])
        for change in ("trials", "effort", "model", "duplicate", "revision"):
            bad = deepcopy(payload)
            if change == "trials": bad["rows"][0]["n_trials"] = 0
            if change == "effort": bad["rows"][0]["metadata"]["reasoning_effort"] = "new-unknown-effort"
            if change == "model": bad["rows"][0]["metadata"]["model_display"] = []
            if change == "duplicate": bad["rows"].append(deepcopy(row))
            if change == "revision": bad["leaderboard"]["dataset_version_ids"] = [None]
            with self.subTest(change=change), self.assertRaises(d.SourceError):
                d.parse_tb_auto(bad)

    def test_v18_terminal_latest_version_replaces_routing_evidence(self):
        from copy import deepcopy
        row = {"metadata": {"model_display": {"label": "Model A"},
                            "agent_display": {"label": "Codex"}, "reasoning_effort": "high"},
               "metrics": {"accuracy": 60}, "n_trials": 330}
        boards = []
        for i, name in enumerate(("4-0-0", "4-1-0", "5-0-0", "10-0-1")):
            boards.insert(0, {"leaderboard": {"name": name, "id": name,
                                             "package": "terminal-bench/terminal-bench"}, "rows": [row]})
            unrelated = deepcopy(boards[0])
            unrelated["leaderboard"].update(name="99-0-0", package="terminal-bench/terminal-bench-cpu")
            tree = [None, None, None, {"state": {"queries": [
                {"state": {"data": b}} for b in [unrelated, *boards]]}}]
            html = "<script>self.__next_f.push(" + json.dumps([1, "1:" + json.dumps(tree)]) + ")</script>"
            with mock.patch.object(d, "http_get_text", return_value=html):
                result = d.refresh(self.cache, self.cfg, MAPPING, {"tb_auto": {"Model A": "model-a"}},
                                   NOW + timedelta(minutes=i), only="tb_auto", force=True)
            self.assertEqual(result["sources"]["tb_auto"]["result"], "updated")
            snap = self.snap()
            evidence = snap["profiles"]["a"]["evidence"]
            self.assertEqual(list(evidence), ["terminal_proxy"])
            cell = evidence["terminal_proxy"]
            self.assertEqual(cell["metric_version"], name.replace("-", "."))
            self.assertEqual(cell["conditions"]["version"], cell["metric_version"])
            self.assertEqual(list(snap["cohorts"]), [f"terminal-bench:{cell['metric_version']}:{name}:Codex"])
        for name in ("latest", "4-1", "4-1-0-preview", "", None):
            bad = deepcopy(boards[0])
            bad["leaderboard"]["name"] = name
            with self.subTest(name=name), self.assertRaises(d.SourceError):
                d.parse_tb_auto(bad)

    def test_v18_terminal_failed_refresh_retains_last_good_and_profile_effort(self):
        rows = [{"metadata": {"model_display": {"label": "GPT-6 Astra"}, "agent_display": {"label": "Codex"},
                              "reasoning_effort": effort}, "metrics": {"accuracy": value}, "n_trials": 330}
                for effort, value in (("high", 50), ("xhigh", 60))]
        payload = {"leaderboard": {"id": "board", "name": "4-0-0"}, "rows": rows}
        tree = [None, None, None, {"state": {"queries": [{"state": {"data": payload}}]}}]
        html = "<script>self.__next_f.push(" + json.dumps([1, "1:" + json.dumps(tree)]) + ")</script>"
        cfg = config([profile("astra", model_id="gpt-6-astra", reasoning_effort="xhigh")])
        with mock.patch.object(d, "http_get_text", return_value=html):
            d.refresh(self.cache, cfg, MAPPING, {}, NOW, only="tb_auto")
        cell = self.snap()["profiles"]["astra"]["evidence"]["terminal_proxy"]
        self.assertEqual(cell["raw"], .6)
        self.assertEqual(cell["conditions"]["reasoning_effort"], "xhigh")
        for bad in (d.SourceError("HTTP 503"), "<html>changed layout</html>"):
            with mock.patch.object(d, "http_get_text", **({"side_effect": bad} if isinstance(bad, Exception) else {"return_value": bad})):
                result = d.refresh(self.cache, cfg, MAPPING, {}, NOW + timedelta(days=8), only="tb_auto", force=True)
            self.assertEqual(result["status"], "failed")
            self.assertEqual(self.snap()["profiles"]["astra"]["evidence"]["terminal_proxy"]["raw"], .6)
            self.assertEqual(self.snap()["sources"]["tb_auto"]["last_success_at"], NOW.isoformat(timespec="seconds"))

    def test_v18_effort_rows_pick_profile_effort(self):
        pages = aa_pages()
        pages[0]["data"][0]["slug"], pages[0]["data"][1]["slug"] = "model-a-high", "model-a"
        self.cfg = config([profile("a", model_id="model-a", reasoning_effort="high"),
                           profile("lo", model_id="model-a", reasoning_effort="low"), profile("dflt")])
        self.aliases = {}
        self.refresh(http=FakeHTTP(pages))
        snap = self.snap()
        a, lo = (snap["profiles"][p]["evidence"]["aa_intelligence"] for p in ("a", "lo"))
        self.assertEqual((a["raw"], lo["raw"]), (50, 30))  # 프로필 effort 행, 없으면 effort 표기 없는 행
        self.assertEqual(snap["ambiguous"], [])

    def test_v18_nearest_effort_row_when_profile_effort_missing(self):
        row = lambda e: {"reasoning_effort": e, "source_model": f"m ({e})"}
        lo, hi, mx = row("low"), row("high"), row("max")
        self.assertIs(d.nearest_effort([lo, mx], "high"), mx)  # high: max 2칸, low 2칸 → 동률이면 상위 effort
        self.assertIs(d.nearest_effort([lo, mx], "medium"), lo)
        self.assertIs(d.nearest_effort([lo, hi], "xhigh"), hi)
        self.assertIsNone(d.nearest_effort([lo, mx], "unknown"))  # 순위 없는 effort는 ambiguous 유지
        self.assertIsNone(d.nearest_effort([row(None), row(None)], "high"))
        self.assertIsNone(d.nearest_effort([row("max"), row("max")], "high"))  # 같은 effort 행 둘

    def test_v18_auto_alias_matches_profile_model_names(self):
        k = d.model_key
        self.assertEqual({k(n)[1] for n in ("Claude Opus 5.5 (High)", "claude-opus-5.5-high", "claude-opus-5-5")}, {"claude-opus-5-5"})
        self.assertEqual(k("GPT-6 Luna (xHigh, Codex Harness)")[1], "gpt-6-luna-xhigh-codex-harness")  # 변형은 자동 매칭 안 함
        # 기존 aliases.toml의 모델(Opus 5.5, Sol 6.1, Argon, Terra)이 정규화 규칙으로 자동 매칭되는지 검증
        cfg = config([profile("opus", model_id="claude-opus-5-5"),
                      profile("sol", model_id="gpt-6.1-sol"),
                      profile("argon", model_id="gemini-4-argon"),
                      profile("terra", model_id="gpt-6.1-terra")])
        auto = d.auto_canonical(cfg)
        for src, target in (("Claude Opus 5.5 (High)", "claude-opus-5-5"),
                            ("claude-opus-5.5-high", "claude-opus-5-5"),
                            ("Claude Opus 5.5 (Max)", "claude-opus-5-5"),
                            ("Claude Opus 5.5 (Medium)", "claude-opus-5-5"),
                            ("Gemini 4 Argon (High)", "gemini-4-argon"),
                            ("gemini-4-argon", "gemini-4-argon"),
                            ("gpt-6.1-sol-max", "gpt-6.1-sol"),
                            ("GPT-6.1 Sol (Max)", "gpt-6.1-sol"),
                            ("gpt-6-1-sol", "gpt-6.1-sol"),
                            ("gpt-6-1-sol-high", "gpt-6.1-sol"),
                            ("gpt-6-1-terra-high", "gpt-6.1-terra"),
                            ("GPT-6.1 Terra (Low)", "gpt-6.1-terra")):
            self.assertEqual(next((auto[key] for key in k(src) if key in auto), None), target)
        pages = aa_pages()
        pages[0]["data"][0]["slug"], pages[0]["data"][1]["slug"] = "Model-A-High", "model-b"
        self.cfg = config([profile("a", model_id="model-a", reasoning_effort="high"), profile("dflt")])
        self.aliases = {}
        res = self.refresh(http=FakeHTTP(pages))
        self.assertEqual(self.snap()["profiles"]["a"]["evidence"]["aa_intelligence"]["raw"], 50)  # alias 없이 연결
        self.assertEqual(res["unmatched_counts"]["aa"], 2)  # model-b, m-c는 프로필이 없어 미매칭
        self.aliases = {"aa": {"Model-A-High": "dflt"}}  # 명시 alias가 자동 매칭보다 우선
        self.refresh(http=FakeHTTP(pages), force=True, now=NOW + timedelta(minutes=1))
        self.assertEqual(self.snap()["profiles"]["dflt"]["evidence"]["aa_intelligence"]["raw"], 50)

    def test_v19_import_conditions_separate_cohorts(self):
        doc = tb_import(rows=[{"model_id": "model-a", "harness_id": "codex-cli",
                               "reasoning_effort": "high", "raw": 0.6},
                              {"model_id": "model-z", "harness_id": "other",
                               "reasoning_effort": "high", "raw": 0.4}])
        obs = d.normalize(d.parse_import(d.validate_import(doc, "tb")))
        self.assertNotEqual(obs[0]["cohort_id"], obs[1]["cohort_id"])
        self.assertEqual([o["normalized"] for o in obs], [0.5, 0.5])
        changed = tb_import(benchmark={**doc["benchmark"], "aggregation": "pass@1_mean_3"})
        self.assertNotEqual(obs[0]["cohort_id"], d.parse_import(changed)[0]["cohort_id"])
        with self.assertRaisesRegex(r.InputError, "aggregation"):
            d.validate_import(tb_import(benchmark={k: v for k, v in doc["benchmark"].items()
                                                   if k != "aggregation"}), "tb")

    def test_v19_v1_cache_migrates_without_dropping_observations(self):
        path = self.cache / "legacy.db"
        legacy = sqlite3.connect(path)
        try:
            with legacy:
                legacy.execute("CREATE TABLE observations(snapshot_id TEXT, evidence_id TEXT, cohort_id TEXT, "
                               "source_model TEXT, harness_id TEXT, reasoning_effort TEXT, raw REAL, normalized REAL, "
                               "scope TEXT, metric_version TEXT, published_at TEXT, evaluated_at TEXT)")
                legacy.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                               ("old", "terminal_exact", "old-cohort", "model-a", "codex-cli", "high", 0.6, 1.0,
                                "exact_profile", "4.0", "2026-10-01", None))
                legacy.execute("PRAGMA user_version = 1")
        finally:
            legacy.close()
        db = d.open_db(path)
        try:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 2)
            self.assertEqual(tuple(db.execute("SELECT raw, conditions FROM observations").fetchone()), (0.6, None))
        finally:
            db.close()

    def test_end_to_end_refresh_then_route(self):
        self.refresh()
        d.refresh(self.cache, self.cfg, MAPPING, self.aliases, NOW, only="tb",
                  import_doc=d.validate_import(tb_import(), "tb"), env=ENV)
        snap, warnings = r.load_snapshot(self.cache)
        with tempfile.TemporaryDirectory() as cwd:
            t = r.validate_task({"schema_version": "1.0", "task_id": "e2e", "round": 1,
                                 "summary": "fix the deploy shell", "prompt": "p", "cwd": cwd})
            res = r.evaluate_v1(t, self.cfg, MAPPING, snap, warnings, NOW)
            legacy = json.loads(json.dumps(snap))
            legacy["profiles"]["a"]["evidence"]["terminal_exact"].pop("conditions")
            legacy["snapshot_id"] = r.snapshot_hash(legacy)
            old = r.evaluate_v1(t, self.cfg, MAPPING, legacy, [], NOW)
            invalid = json.loads(json.dumps(snap))
            invalid["profiles"]["a"]["evidence"]["terminal_exact"]["conditions"] = {"variant": "default"}
            invalid["snapshot_id"] = r.snapshot_hash(invalid)
            with self.assertRaisesRegex(r.InputError, "conditions.suite"):
                r.validate_snapshot(invalid)
        self.assertEqual(res["candidates"][0]["profile"], "a")
        a = res["candidates"][0]
        self.assertEqual((a["coverage"], a["exact_evidence_weight"]), (1.0, 0.7))
        old_terminal = next(e for e in old["candidates"][0]["evidence"] if e["id"] == "terminal_exact")
        self.assertEqual(old_terminal["missing_reason"], "missing_conditions")
        self.assertEqual(d.status(self.cache, NOW, r.config_hash(self.cfg, MAPPING))["snapshot"]["config_matches"], True)

    def test_v212_ttl_refresh_slack_boundary(self):
        self.refresh(now=NOW)
        # 24h source: skipped at ttl-1 (23h), refreshed after ttl-1 (23h+1s), stale boundary stays at 24h.
        http = FakeHTTP()
        res = self.refresh(http, now=NOW + timedelta(hours=23))
        self.assertEqual((res["sources"]["aa"]["result"], len(http.calls)), ("skipped_fresh", 0))
        self.assertFalse(d.status(self.cache, NOW + timedelta(hours=24))["sources"]["aa"]["stale"])
        self.assertTrue(d.status(self.cache, NOW + timedelta(hours=24, seconds=1))["sources"]["aa"]["stale"])
        http = FakeHTTP()
        res = self.refresh(http, now=NOW + timedelta(hours=23, seconds=1))
        self.assertEqual((res["sources"]["aa"]["result"], len(http.calls)), ("unchanged", 2))

        # 168h source: skipped at 167h, refreshed after 167h, stale boundary stays at 168h.
        row = {"metadata": {"model_display": {"label": "Model A"}, "agent_display": {"label": "Codex"},
                            "reasoning_effort": "high"}, "metrics": {"accuracy": 60}, "n_trials": 330}
        data = {"leaderboard": {"name": "4-0-0", "id": "board"}, "rows": [row]}
        tree = [None, None, None, {"state": {"queries": [{"state": {"data": data}}]}}]
        html = "<script>self.__next_f.push(" + json.dumps([1, "1:" + json.dumps(tree)]) + ")</script>"
        with mock.patch.object(d, "http_get_text", return_value=html) as fetch:
            res = d.refresh(self.cache, self.cfg, MAPPING, {}, NOW, only="tb_auto")
            self.assertEqual((res["sources"]["tb_auto"]["result"], fetch.call_count), ("updated", 1))
            res = d.refresh(self.cache, self.cfg, MAPPING, {}, NOW + timedelta(hours=167), only="tb_auto")
            self.assertEqual((res["sources"]["tb_auto"]["result"], fetch.call_count), ("skipped_fresh", 1))
            self.assertFalse(d.status(self.cache, NOW + timedelta(hours=168))["sources"]["tb_auto"]["stale"])
            self.assertTrue(d.status(self.cache, NOW + timedelta(hours=168, seconds=1))["sources"]["tb_auto"]["stale"])
            res = d.refresh(self.cache, self.cfg, MAPPING, {}, NOW + timedelta(hours=167, seconds=1), only="tb_auto")
            self.assertEqual((res["sources"]["tb_auto"]["result"], fetch.call_count), ("unchanged", 2))

    def test_v213_unchanged_refresh_skips_snapshot_writes_and_expires_archives(self):
        first = self.refresh(now=NOW)
        self.assertTrue(first["snapshot_published"])
        snap_path = self.cache / "snapshot.json"
        snap_bytes = snap_path.read_bytes()
        archive = self.cache / "snapshots"
        expired = archive / "expired.json"
        recent = archive / "recent.json"
        expired.write_text("{}", "utf-8")
        recent.write_text("{}", "utf-8")
        old_ts = (NOW - timedelta(days=d.ARCHIVE_DAYS + 1)).timestamp()
        os.utime(expired, (old_ts, old_ts))
        os.utime(recent, (NOW.timestamp(), NOW.timestamp()))

        later = NOW + timedelta(hours=1)
        http = FakeHTTP()
        with mock.patch.object(r, "atomic_write", wraps=r.atomic_write) as aw:
            res = self.refresh(http, now=later)
        self.assertEqual((res["sources"]["aa"]["result"], len(http.calls)), ("skipped_fresh", 0))
        self.assertFalse(res["snapshot_published"])
        self.assertEqual(res["snapshot_id"], first["snapshot_id"])
        self.assertEqual(aw.call_count, 0)
        self.assertEqual(snap_path.read_bytes(), snap_bytes)
        self.assertFalse((self.cache / "snapshot.last-good.json").exists())
        self.assertFalse(expired.exists())
        self.assertTrue(recent.exists())
        self.assertEqual({p.name for p in archive.glob("*.json")}, {f"{first['snapshot_id']}.json", "recent.json"})
        self.assertEqual(d.status(self.cache, later)["snapshot"]["snapshot_id"], first["snapshot_id"])

    def test_v214_skipped_fresh_republishes_on_input_or_snapshot_changes(self):
        prev = self.refresh(now=NOW)["snapshot_id"]
        later = NOW + timedelta(hours=1)
        mapping = dict(MAPPING)

        def refresh_fresh(cfg=None, mp=None, aliases=None):
            http = FakeHTTP()
            res = d.refresh(self.cache, cfg or self.cfg, mp or mapping,
                            self.aliases if aliases is None else aliases,
                            later, only="aa", get_json=http, env=ENV)
            self.assertEqual((res["sources"]["aa"]["result"], len(http.calls)), ("skipped_fresh", 0))
            self.assertTrue(res["snapshot_published"])
            self.assertEqual(self.snap()["snapshot_id"], res["snapshot_id"])
            return res

        # Profile change
        self.cfg = config(self.ps + [profile("extra", model_id="model-extra")])
        res = refresh_fresh()
        self.assertNotEqual(res["snapshot_id"], prev)
        self.assertEqual(json.loads((self.cache / "snapshot.last-good.json").read_text("utf-8"))["snapshot_id"], prev)
        prev = res["snapshot_id"]

        # Alias change
        self.aliases = {"aa": {"m-a": "model-a", "m-b": "model-extra"}}
        res = refresh_fresh()
        self.assertNotEqual(res["snapshot_id"], prev)
        prev = res["snapshot_id"]

        # Category mapping change
        mapping = {**mapping, "general": {"aa_coding": 1.0}}
        res = refresh_fresh(mp=mapping)
        self.assertNotEqual(res["snapshot_id"], prev)
        prev = res["snapshot_id"]

        # Policy version change
        with mock.patch.object(r, "POLICY_VERSION", "9.9"):
            res = refresh_fresh(mp=mapping)
        self.assertNotEqual(res["snapshot_id"], prev)
        # Restore POLICY_VERSION for subsequent checks so snapshot matches current policy
        res = refresh_fresh(mp=mapping)
        prev = res["snapshot_id"]

        # Missing snapshot.json is rewritten without replacing last-good
        last_good_before = (self.cache / "snapshot.last-good.json").read_bytes()
        (self.cache / "snapshot.json").unlink()
        res = refresh_fresh(mp=mapping)
        self.assertEqual((self.cache / "snapshot.last-good.json").read_bytes(), last_good_before)

        # Corrupt JSON snapshot.json is rewritten without promoting corrupt bytes to last-good
        (self.cache / "snapshot.json").write_text('{"truncated": ', "utf-8")
        refresh_fresh(mp=mapping)
        self.assertEqual((self.cache / "snapshot.last-good.json").read_bytes(), last_good_before)

        # Valid JSON with mismatched snapshot_id fails validation and is rewritten without promoting
        bad = self.snap()
        bad["snapshot_id"] = "0" * 64
        (self.cache / "snapshot.json").write_text(json.dumps(bad), "utf-8")
        refresh_fresh(mp=mapping)
        self.assertEqual((self.cache / "snapshot.last-good.json").read_bytes(), last_good_before)

    def test_v215_stripped_tail_fallback_requires_matching_reasoning_effort(self):
        cfg = config([
            profile("codex", model_id="gpt-5.1-codex", reasoning_effort="high"),
            profile("opus", model_id="claude-opus-5-5", reasoning_effort="max"),
            profile("nemo", model_id="nemotron-3", reasoning_effort="high"),
        ])

        # OpenRouter (reasoning_effort=None): -max and -ultra must not match base model.
        rows = [or_row("openai/gpt-5.1-codex-max", "auto-routing", .8),
                or_row("openai/gpt-5.1-codex-ultra", "auto-routing", .9)]
        with mock.patch.object(d, "_http_get", side_effect=or_http(rows)):
            d.refresh(self.cache, cfg, MAPPING, {}, NOW, only="or")
        snap = self.snap()
        self.assertEqual(snap["profiles"]["codex"]["evidence"], {})
        self.assertEqual(set(snap["unmatched"]["or"]), {"gpt-5.1-codex-max", "gpt-5.1-codex-ultra"})

        # Explicit alias still wins even when reasoning_effort is None.
        d.refresh(self.cache, cfg, MAPPING, {"or": {"gpt-5.1-codex-max": "gpt-5.1-codex"}},
                  NOW + timedelta(minutes=1), only="or")
        self.assertIn("or:tau_bench_verified_airline/default", self.snap()["profiles"]["codex"]["evidence"])

        # Model Gap: mismatched/missing effort blocks stripping; matching effort allows stripping.
        mg_bench = [{"id": "b1", "variants": ["v1"]}, {"id": "b2", "variants": ["v1"]}, {"id": "b3", "variants": ["v1"]}]
        mg_scores = [
            {"model_id": "gpt-5.1-codex-max", "benchmark_id": "b1", "variant": "v1", "value": 50,
             "date_observed": "2026-10-01"},
            {"model_id": "gpt-5.1-codex-max", "benchmark_id": "b2", "variant": "v1", "value": 60,
             "effort": "high", "date_observed": "2026-10-01"},
            {"model_id": "gpt-5.1-codex-high", "benchmark_id": "b3", "variant": "v1", "value": 70,
             "effort": "high", "date_observed": "2026-10-01"},
        ]
        mg_http = lambda u, h, b=None: mg_bench if u.endswith("benchmarks.json") else mg_scores
        d.refresh(self.cache, cfg, MAPPING, {}, NOW, only="mg", get_json=mg_http, env=ENV)
        snap = self.snap()
        self.assertNotIn("mg:b1/v1", snap["profiles"]["codex"]["evidence"])
        self.assertNotIn("mg:b2/v1", snap["profiles"]["codex"]["evidence"])
        self.assertEqual(snap["profiles"]["codex"]["evidence"]["mg:b3/v1"]["raw"], 70)
        self.assertEqual(snap["unmatched"]["mg"], ["gpt-5.1-codex-max"])

        # Terminal-Bench (explicit reasoning_effort="high"): -Max model must not match base model.
        tb_row = {"metadata": {"model_display": {"label": "GPT-5.1-Codex-Max"}, "agent_display": {"label": "Codex"},
                               "reasoning_effort": "high"}, "metrics": {"accuracy": 65}, "n_trials": 330}
        tb_data = {"leaderboard": {"name": "4-0-0", "id": "board"}, "rows": [tb_row]}
        tb_tree = [None, None, None, {"state": {"queries": [{"state": {"data": tb_data}}]}}]
        tb_html = "<script>self.__next_f.push(" + json.dumps([1, "1:" + json.dumps(tb_tree)]) + ")</script>"
        with mock.patch.object(d, "http_get_text", return_value=tb_html):
            d.refresh(self.cache, cfg, MAPPING, {}, NOW, only="tb_auto")
        snap = self.snap()
        self.assertNotIn("terminal_proxy", snap["profiles"]["codex"]["evidence"])
        self.assertEqual(snap["unmatched"]["tb_auto"], ["GPT-5.1-Codex-Max"])

        # Arena: Ultra (effort_from_name -> None) must not match base; matching effort tails still match.
        arena_rows = [
            {"model_name": "Nemotron 3 Ultra", "rating": 1200, "category": c, "leaderboard_publish_date": "2026-10-08"}
            for c in ("overall", "math")
        ] + [
            {"model_name": "gpt-5-1-codex-ultra", "rating": 1250, "category": c, "leaderboard_publish_date": "2026-10-08"}
            for c in ("overall", "math")
        ] + [
            {"model_name": "Claude Opus 5.5 (Max)", "rating": 1300, "category": c, "leaderboard_publish_date": "2026-10-08"}
            for c in ("overall", "math")
        ] + [
            {"model_name": "gpt-5-1-codex-high", "rating": 1280, "category": c, "leaderboard_publish_date": "2026-10-08"}
            for c in ("overall", "math")
        ]
        def arena_http(url, headers, budget=None):
            if url == d.ARENA_REVISION_URL:
                return FakeHTTP()(url, headers, budget)
            return arena_rows
        d.refresh(self.cache, cfg, MAPPING, {}, NOW, only="arena", get_json=arena_http, env=ENV)
        snap = self.snap()
        self.assertEqual(snap["profiles"]["nemo"]["evidence"], {})
        self.assertEqual(snap["profiles"]["opus"]["evidence"]["arena_text"]["raw"], 1300)
        self.assertEqual(snap["profiles"]["codex"]["evidence"]["arena_text"]["raw"], 1280)
        self.assertEqual(set(snap["unmatched"]["arena"]), {"Nemotron 3 Ultra", "gpt-5-1-codex-ultra"})

        # Full-name match wins over stripped-tail fallback even when tail == reasoning_effort.
        cfg_both = config([
            profile("codex", model_id="gpt-5.1-codex", reasoning_effort="max"),
            profile("codex_max", model_id="gpt-5.1-codex-max", reasoning_effort="max"),
        ])
        aa_page = [{"tier": "free", "intelligence_index_version": 4.1,
                    "pagination": {"page": 1, "page_size": 1, "total_pages": 1, "has_more": False},
                    "data": [{"slug": "gpt-5-1-codex-max",
                              "evaluations": {"artificial_analysis_intelligence_index": 88,
                                              "artificial_analysis_coding_index": 77}}]}]
        d.refresh(self.cache, cfg_both, MAPPING, {}, NOW, only="aa", get_json=FakeHTTP(pages=aa_page), env=ENV)
        snap = self.snap()
        self.assertNotIn("aa_intelligence", snap["profiles"]["codex"]["evidence"])
        self.assertEqual(snap["profiles"]["codex_max"]["evidence"]["aa_intelligence"]["raw"], 88)

    def test_v216_aa_output_prices_keys_pinned(self):
        pages = [{"tier": "free", "intelligence_index_version": 4.1,
                  "pagination": {"page": 1, "page_size": 7, "total_pages": 1, "has_more": False},
                  "data": [
                      {"slug": "model-a-high", "evaluations": {"artificial_analysis_intelligence_index": 50,
                                                               "artificial_analysis_coding_index": 50},
                       "pricing": {"price_1m_output_tokens": 10}},
                      {"slug": "model-a-low", "evaluations": {"artificial_analysis_intelligence_index": 40,
                                                              "artificial_analysis_coding_index": 40},
                       "pricing": {"price_1m_output_tokens": 15}},
                      {"slug": "gpt-5-1-codex-max", "evaluations": {"artificial_analysis_intelligence_index": 60,
                                                                    "artificial_analysis_coding_index": 60},
                       "pricing": {"price_1m_output_tokens": 25}},
                      {"slug": "gemini-1-0-ultra", "evaluations": {"artificial_analysis_intelligence_index": 55,
                                                                   "artificial_analysis_coding_index": 55},
                       "pricing": {"price_1m_output_tokens": 30}},
                      {"slug": "aliased-slug-max", "evaluations": {"artificial_analysis_intelligence_index": 45,
                                                                   "artificial_analysis_coding_index": 45},
                       "pricing": {"price_1m_output_tokens": 12}},
                      {"slug": "free-model", "evaluations": {"artificial_analysis_intelligence_index": 30,
                                                             "artificial_analysis_coding_index": 30},
                       "pricing": {"price_1m_output_tokens": 0}},
                      {"slug": "unpriced-model", "evaluations": {"artificial_analysis_intelligence_index": 20,
                                                                 "artificial_analysis_coding_index": 20}},
                  ]}]
        self.refresh(http=FakeHTTP(pages=pages))
        prices = d.aa_output_prices(self.cache, {"aa": {"aliased-slug-max": "Custom.Model-Max"}})
        self.assertEqual(prices, {
            "model-a": 15,
            "gpt-5-1-codex": 25,
            "gemini-1-0": 30,
            "custom-model-max": 12,
        })


MG_BENCH = [{"id": "deepswe", "variants": ["default"]}, {"id": "hle", "variants": ["no_tools", "with_tools"]}]
MG_SCORES = [{"model_id": "mg-a", "benchmark_id": "deepswe", "variant": "default", "value": 40, "harness": "deepswe-official",
              "source_type": "independent", "source_url": "https://x", "date_observed": "2026-09-01", "notes": ""},
             {"model_id": "mg-b", "benchmark_id": "deepswe", "variant": "default", "value": 55.5, "harness": "vendor-self-report",
              "source_type": "self-reported", "source_url": "https://y", "date_observed": "2026-09-02", "notes": ""},
             {"model_id": "mg-a", "benchmark_id": "hle", "variant": "no_tools", "value": 30, "harness": "artificial-analysis",
              "source_type": "independent", "source_url": "https://z", "date_observed": "2026-08-01", "effort": "high", "notes": ""}]


class FakeHTTP2(FakeHTTP):
    """+ The Model Gap, + agent config(score 컬럼). 요청 URL을 기록한다."""

    def __call__(self, url, headers, budget=None):
        if url.startswith(d.MG_URL):
            self.calls.append(url)
            if budget is not None:
                budget["used"] += 1
            return MG_BENCH if url.endswith("benchmarks.json") else MG_SCORES
        body = super().__call__(url, headers, budget)
        if "/agent/latest-" in url:
            body = [{k if k != "rating" else "score": (v / 10000 if k == "rating" else v) for k, v in x.items()} for x in body]
        return body


def or_row(slug, provider, acc, perma=None, bench="tau_bench_verified_airline", when="2026-10-10T00:00:00Z"):
    return {"benchmark": bench, "benchmark_page_url": f"https://openrouter.ai/benchmarks/{bench}",
            "model_permaslug": perma or slug, "model_slug": slug, "model_name": slug, "provider_name": provider,
            "accuracy": acc, "accuracy_std_dev": None, "run_count": 1, "total_questions": 50,
            "avg_cost_per_task_usd": 0.1, "last_run_timestamp": when}


def or_http(rows, day="2026-10-12", sha=None, url=None):
    """OpenRouter export fake: manifest bytes, then the dated file's raw bytes."""
    body = json.dumps({"dataset": "benchmark-leaderboard", "rows": rows}).encode()
    url = url or f"{d.OR_URL}/{day}.json"
    man = json.dumps({"snapshot_date": day, "files": {"json": {"url": url, "sha256": sha or hashlib.sha256(body).hexdigest()}}})
    return lambda u, h, budget=None: man.encode() if u.endswith("latest.manifest.json") else body


class P1Sources(unittest.TestCase):
    """wiki unit 수집: arena:* 추가 cohort, Model Gap 어댑터, OpenRouter export."""

    def setUp(self):
        self.cache = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.cfg = config([profile("a", model_id="model-a"), profile("b", model_id="model-b")])

    def test_v65_openrouter_representative_row_and_namespace(self):
        rows = [or_row("vendor/model-a", "auto-routing", .7), or_row("vendor/model-a", "Prov1", .9),
                or_row("vendor/model-b", "Prov1", .5), or_row("vendor/model-b", "Prov2", .6), or_row("vendor/model-b", "Prov3", .8),
                # 날짜 버전 둘이 같은 slug: 최신 run 버전만, 점수가 높아도 옛 버전은 탈락
                or_row("vendor/model-a", "auto-routing", .99, perma="vendor/model-a-0901", bench="gpqa_diamond", when="2026-09-01T00:00:00Z"),
                or_row("vendor/model-a", "auto-routing", .8, bench="gpqa_diamond"),
                {**or_row(None, "auto-routing", .4, perma="vendor/model-a-0101"), "model_slug": None},
                or_row("vendor/model-a-5", "auto-routing", .1)]  # 다른 모델(5 vs 5.5 같은 꼬리)과 섞이지 않는다
        with mock.patch.object(d, "_http_get", side_effect=or_http(rows)):
            res = d.refresh(self.cache, self.cfg, MAPPING, {}, NOW, only="or")
        self.assertEqual(res["sources"]["or"]["result"], "updated")
        snap = json.loads((self.cache / "snapshot.json").read_text("utf-8"))
        a, b = (snap["profiles"][p]["evidence"] for p in ("a", "b"))
        tau, gpqa = "or:tau_bench_verified_airline/default", "or:gpqa_diamond/default"
        self.assertEqual((a[tau]["raw"], a[tau]["conditions"]["representative"]), (70.0, "auto"))
        self.assertEqual((b[tau]["raw"], b[tau]["conditions"]["representative"], b[tau]["conditions"]["providers"]),
                         (60.0, "median_provider", 3))
        self.assertEqual((a[gpqa]["raw"], a[gpqa]["conditions"]["dropped_permaslugs"]), (80.0, ["vendor/model-a-0901"]))
        self.assertEqual(snap["sources"]["or"]["published_at"], "2026-10-12")
        self.assertEqual(set(snap["unmatched"]["or"]), {"model-a-0101", "model-a-5"})

    def test_v65_openrouter_export_failures_keep_last_good(self):
        rows = [or_row("vendor/model-a", "auto-routing", .7)]
        with mock.patch.object(d, "_http_get", side_effect=or_http(rows)):
            d.refresh(self.cache, self.cfg, MAPPING, {}, NOW, only="or")
        bad = {"checksum": or_http(rows, sha="0" * 64), "foreign host": or_http(rows, url="https://evil.example/x.json"),
               "old export": or_http(rows, day="2026-09-30"), "bad row": or_http([{**rows[0], "accuracy": 70}]),
               "manifest fields": lambda u, h, budget=None: b"{}", "404": mock.Mock(side_effect=d.SourceError("HTTP 404"))}
        for name, http in bad.items():
            with self.subTest(name), mock.patch.object(d, "_http_get", side_effect=http):
                res = d.refresh(self.cache, self.cfg, MAPPING, {}, NOW + timedelta(days=2), only="or", force=True)
                self.assertEqual(res["status"], "failed")
                snap = json.loads((self.cache / "snapshot.json").read_text("utf-8"))
                self.assertEqual(snap["profiles"]["a"]["evidence"]["or:tau_bench_verified_airline/default"]["raw"], 70.0)
                self.assertEqual(snap["sources"]["or"]["last_success_at"], NOW.isoformat(timespec="seconds"))

    def test_v62_model_gap_units_and_conditions(self):
        res = d.refresh(self.cache, self.cfg, MAPPING, {"mg": {"mg-a": "model-a", "mg-b": "model-b"}}, NOW,
                        only="mg", get_json=FakeHTTP2(), env=ENV)
        self.assertEqual((res["status"], res["sources"]["mg"]["requests"]), ("ok", 2))
        snap = json.loads((self.cache / "snapshot.json").read_text("utf-8"))
        a, b = (snap["profiles"][p]["evidence"] for p in ("a", "b"))
        self.assertEqual((a["mg:deepswe/default"]["normalized"], b["mg:deepswe/default"]["normalized"]), (0.0, 1.0))
        self.assertEqual(a["mg:hle/no_tools"]["cohort_id"], "mg:hle/no_tools")  # 변형은 별도 cohort
        self.assertEqual((b["mg:deepswe/default"]["conditions"]["source_type"], a["mg:hle/no_tools"]["conditions"]["reasoning_effort"]),
                         ("self-reported", "high"))
        self.assertIsNone(a["mg:deepswe/default"]["conditions"]["agent_scaffold"])  # 평가기관 ≠ 스캐폴드
        bad = {"unknown variant": [{**MG_SCORES[0], "variant": "xhigh"}], "non-number": [{**MG_SCORES[0], "value": "40"}],
               "duplicate": [MG_SCORES[0], MG_SCORES[0]]}
        for name, scores in bad.items():
            with self.subTest(name), self.assertRaises(d.SourceError):
                d.parse_mg({"benchmarks": MG_BENCH, "scores": scores})

    def test_v62_wiki_arena_units_collected_once_with_separate_cohorts(self):
        units = {"arena:agent/overall": {"adoption": "active"}, "arena:text_style_control/math": {"adoption": "candidate"},
                 "arena:text_to_image/overall": {"adoption": "excluded"}, "mg:deepswe/default": {"adoption": "active"}}
        http = FakeHTTP2()
        res = d.refresh(self.cache, self.cfg, MAPPING, {"arena": {"arena-149": "model-a", "arena-0": "model-b"}}, NOW,
                        only="arena", get_json=http, env=ENV, index={"units": units})
        # revision + config(legacy 4 + agent 1)별 parquet 1개. text math는 legacy와 같은 config라 재요청 없음, excluded는 수집 안 함
        self.assertEqual(res["sources"]["arena"]["requests"], 1 + 5)
        self.assertFalse([u for u in http.calls if "text_to_image" in u])
        ev = json.loads((self.cache / "snapshot.json").read_text("utf-8"))["profiles"]["a"]["evidence"]
        self.assertEqual(ev["arena:agent/overall"]["conditions"]["metric"], "score")
        self.assertEqual(ev["arena:text_style_control/math"]["normalized"], ev["arena_text_math"]["normalized"])  # 모집단 이중 계산 없음
        self.assertNotEqual(ev["arena:text_style_control/math"]["cohort_id"], ev["arena_text_math"]["cohort_id"])

    def test_v62_arena_effort_from_model_name(self):
        names = {"Claude Opus 5.5 (High)": "high", "gpt-6.1-sol-max": "max", "GPT-5.4 (High, Codex Harness)": "high",
                 "claude-opus-5.5-medium": "medium", "Gemini 3 Pro": None, "gpt-oss-120b": None}
        self.assertEqual({n: d.effort_from_name(n) for n in names}, names)
        aa = {"claude-opus-5-5-high": "high", "gpt-6-1-sol-xhigh": "xhigh", "gpt-6-sol-non-reasoning": None, "gemini-4-argon": None,
              "gemini-3-5-flash-minimal": "minimal", "gemini-1-0-ultra": None, "Nemotron 3 Ultra": None}  # Ultra names a product
        self.assertEqual({n: d.effort_from_name(n) for n in aa}, aa)  # AA slugs carry the effort as a suffix too
        rows = [{"model_name": n, "rating": 1000 + i, "rank": i, "leaderboard_publish_date": "2026-10-08"}
                for i, n in enumerate(names)]
        payload = {"revision": "r", "cohorts": {e: rows for e in d.ARENA_COHORTS}}
        got = {o["source_model"]: (o["reasoning_effort"], o["conditions"]["reasoning_effort"])
               for o in d.parse_arena(payload) if o["evidence_id"] == "arena_text"}
        self.assertEqual(got, {n: (e, e) for n, e in names.items()})  # column and conditions agree, so snapshots show the effort

    def test_v62_arena_agent_index_configs_read_index_score(self):
        rows = [{"model_name": f"m{i}", "index_score": 1200.0 + i, "raw_score": None, "rank": i, "category": "code",
                 "leaderboard_publish_date": "2026-11-22"} for i in range(3)]
        payload = {"revision": "r", "cohorts": {"arena:agent_capability/code": rows},
                   "spec": {"arena:agent_capability/code": ("agent_capability", "code")}}
        obs = d.parse_arena(payload)
        self.assertEqual([(o["raw"], o["conditions"]["metric"]) for o in obs], [(1200.0, "index_score"), (1201.0, "index_score"), (1202.0, "index_score")])

    def test_v62_arena_parquet_decode(self):
        try:
            import pyarrow as pa, pyarrow.parquet as pq
        except ImportError:
            self.skipTest("pyarrow not installed")
        buf = io.BytesIO()
        pq.write_table(pa.Table.from_pylist([{"model_name": "m", "rating": 1.5, "rank": 1, "category": "overall"}]), buf)
        self.assertEqual(d._parquet_rows(buf.getvalue()), [{"model_name": "m", "rating": 1.5, "rank": 1, "category": "overall"}])
        with self.assertRaisesRegex(d.SourceError, "invalid parquet"):
            d._parquet_rows(b"not parquet")
        with self.assertRaisesRegex(d.SourceError, "no latest parquet"):  # 목록에 없는 config는 요청 없이 실패
            d._arena_rows(lambda *a: self.fail("requested"), "rev1", ["webdev/full-00000-of-00001.parquet"], "webdev")

    def test_v62_wiki_arena_unit_failure_is_isolated(self):
        def flaky(fail_config):
            http = FakeHTTP2()
            base = http.__call__
            def call(url, headers, budget=None):
                if f"/{fail_config}/latest-" in url:
                    raise d.SourceError("HTTP 500")
                return base(url, headers, budget)
            return call
        spec = {**d.ARENA_COHORTS, "arena:agent/overall": ("agent", "overall")}
        payload, _, _ = d.fetch_arena(flaky("agent"), ENV, spec)
        self.assertEqual((sorted(payload["spec"]), payload["failed"]), (sorted(d.ARENA_COHORTS), {"arena:agent/overall": "HTTP 500"}))
        self.assertEqual({o["evidence_id"] for o in d.parse_arena(payload)}, set(d.ARENA_COHORTS))
        with self.assertRaises(d.SourceError):  # legacy evidence 실패는 기존대로 source 실패 → last-good 유지
            d.fetch_arena(flaky("webdev"), ENV, spec)


def wiki_page(lifecycle, table, rows):
    body = "\n".join(f"[[{table}]]\n" + "\n".join(f"{k} = {json.dumps(v)}" if not isinstance(v, dict) else
                                                  f"{k} = {{ " + ", ".join(f"{a} = {json.dumps(x)}" for a, x in v.items()) + " }"
                                                  for k, v in row.items()) + "\n" for row in rows)
    return f"---\ntitle: >-\n    t\nlifecycle: {lifecycle}\n---\n# t\n\n## Index\n\n```toml\n{body}```\n\n## Sources\n"


def unit(uid, adoption="active", **facets):
    return {"id": uid, "desc": "d", "metric": "elo", "status": "current", "adoption": adoption,
            "facets": facets or {"task": ["coding"]}}


class P1Wiki(unittest.TestCase):
    """Wiki → index.json 컴파일 (wiki/AGENTS.md 계약). 합성 vault, 네트워크 없음."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.vault, self.cache = Path(self.tmp.name) / "wiki", Path(self.tmp.name) / "cache"
        self.write("AGENTS.md", "schema")
        self.write("concepts/facets/task.md", wiki_page("reviewed", "facet", [
            {"id": "coding", "desc": "d", "detect": "rule:code_block_or_code_ext", "evidence": "official"},
            {"id": "math", "desc": "d", "detect": "self", "evidence": "official"}]))
        self.write("concepts/facets/lang.md", wiki_page("draft", "facet", [
            {"id": "ko", "desc": "d", "detect": "rule:script(hangul)", "evidence": "official"}]))

    def write(self, rel, text):
        p = self.vault / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def compile(self):
        from bench_router import wiki
        return wiki.compile_wiki(self.vault)

    def test_v61_wiki_draft_pages_excluded_and_postings_active_only(self):
        self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [
            unit("arena:text_style_control/coding"), unit("arena:text_style_control/math", task=["math", "coding"]),
            unit("mg:deepswe/default", "candidate"), unit("hf:x/y", "excluded") | {"facets": {}},
            unit("or:tau_bench_verified_airline/default", "candidate")]))
        self.write("entities/benchmarks/b.md", wiki_page("draft", "unit", [unit("swe_verified_exact")]))
        idx = self.compile()
        self.assertEqual(set(idx["facets"]), {"task"})  # draft facet 페이지(lang) 제외
        self.assertEqual(set(idx["units"]), {"arena:text_style_control/coding", "arena:text_style_control/math",
                                             "mg:deepswe/default", "hf:x/y", "or:tau_bench_verified_airline/default"})  # draft 벤치마크 페이지 제외
        self.assertEqual(idx["postings"], {"task:coding": ["arena:text_style_control/coding", "arena:text_style_control/math"],
                                           "task:math": ["arena:text_style_control/math"]})
        self.assertEqual(idx["units"]["mg:deepswe/default"]["page"], "entities/benchmarks/a.md")

    def test_v61_wiki_rejects_invalid_units(self):
        bad = {"unknown facet value": unit("arena:x/y", task=["painting"]),
               "draft facet page value": unit("arena:x/y", lang=["ko"]),
               "unknown id format": unit("nope"),
               "id without variant": unit("or:tau_bench_verified_airline"),
               "bad adoption": unit("arena:x/y", "maybe"),
               "empty facets": unit("arena:x/y") | {"facets": {}},
               "unknown key": unit("arena:x/y") | {"weight": 0.5}}
        for name, u in bad.items():
            with self.subTest(name):
                self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [u]))
                with self.assertRaises(r.InputError):
                    self.compile()
        with self.subTest("duplicate across pages"):
            self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [unit("arena:x/y")]))
            self.write("entities/benchmarks/b.md", wiki_page("reviewed", "unit", [unit("arena:x/y")]))
            with self.assertRaisesRegex(r.InputError, "duplicate unit"):
                self.compile()

    def test_v61_wiki_cli_check_and_failure_keeps_previous_index(self):
        from bench_router import cli
        self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [unit("arena:x/y")]))
        base = ["--cache-dir", str(self.cache), "wiki", "compile", "--vault", str(self.vault)]
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(cli.main(base + ["--check"]), 0)
        self.assertIsNone(json.loads(out.getvalue())["written"])
        self.assertFalse((self.cache / "index.json").exists())
        with mock.patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(cli.main(base), 0)
        before = (self.cache / "index.json").read_bytes()
        self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [unit("arena:x/y", task=["painting"])]))
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(cli.main(base), 2)
        self.assertEqual(json.loads(out.getvalue())["error"]["code"], "validation")
        self.assertEqual((self.cache / "index.json").read_bytes(), before)

    def test_v276_payload_refused_at_storage_fails_its_source_only(self):
        db = d.open_db(Path(self.tmp.name) / "t.db")
        def mg(url, h, b=None):  # effort must be text: sqlite refuses the list when the row is stored
            if url.endswith("benchmarks.json"):
                return [{"id": "swe", "variants": ["verified"]}]
            return [{"benchmark_id": "swe", "variant": "verified", "model_id": "model-a", "value": 70.0,
                     "date_observed": "2026-10-01", "effort": ["high"]}]
        res = d.refresh_source(db, "mg", datetime.now(timezone.utc), get_json=mg, env={})
        self.assertEqual((res["result"], res["last_good_kept"]), ("failed", False))
        self.assertEqual(db.execute("SELECT failure_count, current_snapshot FROM sources WHERE id='mg'").fetchone()[:], (1, None))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0], 0)
        big = lambda url, h, b=None: ([{"id": "swe", "variants": ["verified"]}] if url.endswith("benchmarks.json") else
                                      [{"benchmark_id": "swe", "variant": "verified", "model_id": "model-a", "value": 10 ** 30,
                                        "date_observed": "2026-10-01", "effort": "high"}])
        res = d.refresh_source(db, "mg", datetime.now(timezone.utc), get_json=big, env={})
        self.assertEqual((res["result"], res["error"][:13]), ("failed", "OverflowError"))  # past sqlite's 64-bit integer
        with self.assertRaisesRegex(d.SourceError, "invalid JSON"):
            d._json(b"[" * 200000)  # nesting deeper than the parser's recursion limit

    def test_malformed_payload_fails_one_source_and_keeps_others(self):
        db = d.open_db(Path(self.tmp.name) / "t.db")
        bad = lambda url, h, b=None: [{"id": "x", "variants": [{}]}] if url.endswith("benchmarks.json") else [{"x": 1}]
        res = d.refresh_source(db, "mg", datetime.now(timezone.utc), get_json=bad, env={})
        self.assertEqual(res["result"], "failed")
        self.assertIn("TypeError", res["error"])
        self.assertEqual(db.execute("SELECT failure_count FROM sources WHERE id='mg'").fetchone()[0], 1)

    def test_v61_refresh_reports_wiki_error_without_failing(self):
        import argparse
        from bench_router import cli
        args = argparse.Namespace(config_dir=Path(self.tmp.name), cache_dir=self.cache, vault=self.vault,
                                  import_file=None, source=None, force=False)
        with mock.patch.object(cli, "_config", return_value=(None, None)), \
                mock.patch.object(d, "load_aliases", return_value={}), \
                mock.patch.object(d, "refresh", return_value={"status": "ok"}):
            self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [unit("arena:x/y")]))
            self.assertEqual(cli._refresh(args)["wiki_index"]["units"], 1)
            self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [unit("arena:x/y", task=["painting"])]))
            res = cli._refresh(args)
        self.assertEqual((res["status"], res["wiki_index"]["status"]), ("ok", "error"))
        self.assertEqual(len(json.loads((self.cache / "index.json").read_text())["units"]), 1)

    def test_v61_repo_wiki_compiles_when_reviewed(self):
        """저장소 wiki/ 내용 자체의 계약 검사: 전 페이지를 reviewed로 가정해 컴파일."""
        import shutil
        from bench_router import cli, wiki
        shutil.rmtree(self.vault)
        shutil.copytree(cli.WIKI_VAULT, self.vault)
        for p in self.vault.rglob("*.md"):
            p.write_text(p.read_text(encoding="utf-8").replace("\nlifecycle: draft\n", "\nlifecycle: reviewed\n"),
                         encoding="utf-8")
        idx = wiki.compile_wiki(self.vault)
        self.assertEqual(set(idx["facets"]), set(wiki.AXES))
        active = {u for ids in idx["postings"].values() for u in ids}
        self.assertEqual(active, {k for k, u in idx["units"].items() if u["adoption"] == "active"})
        self.assertTrue(set(d.EVIDENCE_IDS) & set(idx["units"]))

    def test_v65_bundled_index_matches_repo_wiki(self):
        """wiki 없는 설치는 내장 index.json을 쓴다: 위키를 고치면 `wiki compile` 결과로 다시 만들어야 한다."""
        from bench_router import cli, evidence, wiki
        idx = wiki.compile_wiki(cli.WIKI_VAULT)
        self.assertEqual(json.loads(evidence.BUNDLED_INDEX.read_text("utf-8")), json.loads(json.dumps(idx)))

    def test_v66_task_parent_compiles_without_relabelling(self):
        from bench_router import evidence, wiki
        self.write("concepts/facets/task.md", wiki_page("reviewed", "facet", [
            {"id": "debugging", "desc": "d", "detect": "self", "evidence": "name_only", "parent": "coding"},
            {"id": "coding", "desc": "d", "detect": "rule:code_block_or_code_ext", "evidence": "official"},
            {"id": "math", "desc": "d", "detect": "self", "evidence": "official"},
            {"id": "code_review", "desc": "d", "detect": "self", "evidence": "official", "parent": "coding"}]))
        self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [
            unit("arena:x/debug", task=["debugging"]),
            unit("arena:x/code", task=["coding"])]))
        idx = self.compile()
        self.assertEqual(idx["facets"]["task"]["debugging"],
                         {"desc": "d", "detect": "self", "evidence": "name_only", "parent": "coding"})
        self.assertEqual(idx["facets"]["task"]["code_review"]["parent"], "coding")
        self.assertEqual(idx["facets"]["task"]["coding"],
                         {"desc": "d", "detect": "rule:code_block_or_code_ext", "evidence": "official"})
        self.assertNotIn("parent", idx["facets"]["task"]["math"])
        self.assertEqual(idx["units"]["arena:x/debug"]["facets"], {"task": ["debugging"]})
        self.assertEqual(idx["postings"], {
            "task:coding": ["arena:x/code"],
            "task:debugging": ["arena:x/debug"],
        })
        wiki.write_index(self.cache, idx)
        self.assertEqual(evidence.load_index(self.cache), idx)

    def test_v67_invalid_task_parents_are_rejected(self):
        base_task = [
            {"id": "coding", "desc": "d", "detect": "rule:code_block_or_code_ext", "evidence": "official"},
            {"id": "math", "desc": "d", "detect": "self", "evidence": "official"},
        ]
        bad_tasks = {
            "self reference": [
                {"id": "coding", "desc": "d", "detect": "self", "evidence": "official", "parent": "coding"},
            ],
            "unknown parent": base_task + [
                {"id": "debugging", "desc": "d", "detect": "self", "evidence": "official", "parent": "missing"},
            ],
            "parent chain": [
                {"id": "coding", "desc": "d", "detect": "self", "evidence": "official"},
                {"id": "debugging", "desc": "d", "detect": "self", "evidence": "official", "parent": "coding"},
                {"id": "unit_test", "desc": "d", "detect": "self", "evidence": "official", "parent": "debugging"},
            ],
            "parent cycle": [
                {"id": "a", "desc": "d", "detect": "self", "evidence": "official", "parent": "b"},
                {"id": "b", "desc": "d", "detect": "self", "evidence": "official", "parent": "a"},
            ],
            "empty parent": base_task + [
                {"id": "debugging", "desc": "d", "detect": "self", "evidence": "official", "parent": ""},
            ],
            "whitespace parent": base_task + [
                {"id": "debugging", "desc": "d", "detect": "self", "evidence": "official", "parent": "   "},
            ],
            "non-string parent": base_task + [
                {"id": "debugging", "desc": "d", "detect": "self", "evidence": "official", "parent": 123},
            ],
        }
        for name, rows in bad_tasks.items():
            with self.subTest(name):
                self.write("concepts/facets/task.md", wiki_page("reviewed", "facet", rows))
                with self.assertRaises(r.InputError):
                    self.compile()
        with self.subTest("parent on non-task axis"):
            self.write("concepts/facets/task.md", wiki_page("reviewed", "facet", base_task))
            self.write("concepts/facets/lang.md", wiki_page("reviewed", "facet", [
                {"id": "en", "desc": "d", "detect": "self", "evidence": "official"},
                {"id": "ko", "desc": "d", "detect": "rule:script(hangul)", "evidence": "official", "parent": "en"},
            ]))
            with self.assertRaisesRegex(r.InputError, "only allowed on task"):
                self.compile()

    def test_v68_cached_index_validates_task_parents(self):
        import copy
        from bench_router import evidence, wiki
        self.write("concepts/facets/task.md", wiki_page("reviewed", "facet", [
            {"id": "coding", "desc": "d", "detect": "rule:code_block_or_code_ext", "evidence": "official"},
            {"id": "debugging", "desc": "d", "detect": "self", "evidence": "name_only", "parent": "coding"},
        ]))
        self.write("concepts/facets/lang.md", wiki_page("reviewed", "facet", [
            {"id": "en", "desc": "d", "detect": "self", "evidence": "official"},
            {"id": "ko", "desc": "d", "detect": "rule:script(hangul)", "evidence": "official"},
        ]))
        self.write("entities/benchmarks/a.md", wiki_page("reviewed", "unit", [unit("arena:x/y")]))
        base = self.compile()
        wiki.write_index(self.cache, base)
        self.assertEqual(evidence.load_index(self.cache), base)

        def mutated(fn):
            idx = copy.deepcopy(base)
            fn(idx)
            return idx

        bad_cases = {
            "self reference": mutated(lambda i: i["facets"]["task"]["coding"].__setitem__("parent", "coding")),
            "unknown parent": mutated(lambda i: i["facets"]["task"]["debugging"].__setitem__("parent", "missing")),
            "parent chain": mutated(lambda i: i["facets"]["task"].__setitem__(
                "unit_test", {"desc": "d", "detect": "self", "evidence": "official", "parent": "debugging"})),
            "parent cycle": mutated(lambda i: i["facets"]["task"]["coding"].__setitem__("parent", "debugging")),
            "empty parent": mutated(lambda i: i["facets"]["task"]["debugging"].__setitem__("parent", "")),
            "null parent": mutated(lambda i: i["facets"]["task"]["debugging"].__setitem__("parent", None)),
            "non-string parent": mutated(lambda i: i["facets"]["task"]["debugging"].__setitem__("parent", 123)),
            "parent on non-task axis": mutated(lambda i: i["facets"]["lang"]["ko"].__setitem__("parent", "en")),
        }
        for name, bad in bad_cases.items():
            with self.subTest(name):
                with self.assertRaises(r.InputError):
                    evidence._validate_index(bad)
                wiki.write_index(self.cache, bad)
                self.assertIsNone(evidence.load_index(self.cache))

        with self.subTest("bundled index fallback validates parents"):
            bad_bundled = Path(self.tmp.name) / "bad_bundled.json"
            bad_bundled.write_text(json.dumps(bad_cases["parent chain"]), encoding="utf-8")
            empty_cache = Path(self.tmp.name) / "empty_cache"
            with mock.patch.object(evidence, "BUNDLED_INDEX", bad_bundled):
                self.assertIsNone(evidence.load_index(empty_cache))


class P1Installation(unittest.TestCase):
    def test_v62_init_creates_valid_defaults_and_preserves_existing_files(self):
        from bench_router import cli
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            config_dir = base / "config" / "bench-router"
            env = {"XDG_CONFIG_HOME": str(base / "config"), "XDG_CACHE_HOME": str(base / "cache")}
            with mock.patch.dict(os.environ, env), \
                    mock.patch("urllib.request.urlopen", side_effect=AssertionError("offline init")):
                output = io.StringIO()
                with mock.patch("sys.stdout", output):
                    self.assertEqual(cli.main(["init"]), 0)
                self.assertEqual(len(json.loads(output.getvalue())["created"]), 3)
                self.assertTrue(r.load_profiles(config_dir / "profiles.toml")["profile"])
                self.assertEqual(d.load_aliases(config_dir / "aliases.toml"), {})  # template only: refresh links standard names
                self.assertTrue((config_dir / "env").is_file())
                profiles = config_dir / "profiles.toml"
                profiles.write_text("# user configuration\n", encoding="utf-8")
                (config_dir / "aliases.toml").unlink()
                output = io.StringIO()
                with mock.patch("sys.stdout", output):
                    self.assertEqual(cli.main(["init"]), 0)
                result = json.loads(output.getvalue())
                self.assertEqual(sorted(result["kept"]), sorted([str(profiles), str(config_dir / "env")]))
                self.assertEqual(result["created"], [str(config_dir / "aliases.toml")])
                self.assertEqual(profiles.read_text(), "# user configuration\n")
                self.assertFalse((base / "cache").exists())
            override = base / "override"
            with mock.patch("sys.stdout", io.StringIO()):
                self.assertEqual(cli.main(["--config-dir", str(override), "init"]), 0)
            self.assertTrue((override / "profiles.toml").is_file())
            self.assertTrue((override / "env").is_file())

    def test_v63_bundled_defaults_match_examples(self):
        from bench_router import cli
        root = Path(__file__).parent
        defaults = Path(cli.__file__).with_name("defaults")
        self.assertEqual((root / ".env.example").read_bytes(), (defaults / "env").read_bytes())

    def test_v64_installed_refresh_uses_bundled_index_without_a_vault(self):
        import argparse
        from bench_router import cli, evidence
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            args = argparse.Namespace(config_dir=base / "config", cache_dir=base / "cache",
                                      vault=None, import_file=None, source="mg", force=False)
            cli._init(args)
            with mock.patch.object(cli, "WIKI_VAULT", base / "missing-wiki"), \
                    mock.patch.object(d, "refresh", return_value={"status": "ok"}) as refresh:
                result = cli._refresh(args)
            self.assertEqual(result["wiki_index"]["status"], "ok")
            self.assertEqual(result["wiki_index"]["source"], "compiled_index")
            self.assertEqual(refresh.call_args.kwargs["index"], evidence.load_index(args.cache_dir))


def pblock(pid, model, enabled="true", note=""):
    return (f'[[profile]]\n{note}id = "{pid}"\nenabled = {enabled}\nkind = "codex"\nexecutable = "codex"\nargs = []\n'
            f'model_id = "{model}"\nharness_id = "codex-cli"\nreasoning_effort = "high"\nconfig_revision = "r1"\n'
            'cost_tier = "medium"\ninference_local = false\ncontext_tokens = 1000\ncapabilities = []\n')


NOTE = "# bench-router retired: old-m (openai_codex_models)\n"
PROFILES = ('# hand-tuned profiles\nschema_version = "2.0"\n\n' + pblock("keep", "live-m") + "\n# a user note\n"
            + pblock("old", "old-m", "true  # unbanned by user 2026-11-09") + "\n" + pblock("old-off", "old-m", "false"))
RETIRED = ('# hand-tuned profiles\nschema_version = "2.0"\n\n' + pblock("keep", "live-m") + "\n# a user note\n"
           + pblock("old", "old-m", "false  # unbanned by user 2026-11-09", NOTE) + "\n" + pblock("old-off", "old-m", "false"))


class P1Retired(unittest.TestCase):
    """refresh disables profiles whose models a vendor notice in guidelines.toml lists as retired."""

    def setUp(self):
        from bench_router import cli, decision
        self.cli = cli
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.conf, self.cache, self.guide = tmp / "config", tmp / "cache", tmp / "guidelines.toml"
        self.conf.mkdir()
        self.path = self.conf / "profiles.toml"
        self.path.write_bytes(PROFILES.encode())
        (self.conf / "aliases.toml").write_bytes(Path(cli.__file__).with_name("defaults").joinpath("aliases.toml").read_bytes())
        self.set_retired(["old-m"])
        self.enterContext(mock.patch.object(decision, "GUIDELINES", self.guide))
        self.enterContext(mock.patch("urllib.request.urlopen", side_effect=AssertionError("network disabled in tests")))
        self.enterContext(mock.patch.object(d, "http_get_text", side_effect=d.SourceError("HTTP 503")))
        self.enterContext(mock.patch.object(d.sys, "stderr", io.StringIO()))
        self.enterContext(mock.patch.object(cli, "WIKI_VAULT", tmp / "missing-wiki"))

    def set_retired(self, models):
        from bench_router import decision
        text = decision.GUIDELINES.read_text("utf-8") if not self.guide.exists() else self.base
        text = re.sub(r"(?m)^retired = .*\n", "", text)  # the test owns the only retired list
        self.base = text
        head = "[sources.openai_codex_models]\n"
        self.guide.write_text(text.replace(head, head + f"retired = {json.dumps(models)}\n"), "utf-8")

    def test_v197_bundled_retired_lists_are_valid_and_spare_the_bundled_defaults(self):
        from bench_router import decision, routing
        with mock.patch.object(decision, "GUIDELINES", Path(decision.__file__).with_name("guidelines.toml")):
            retired = routing.retired_models(decision.load_guidelines()["sources"])
        self.assertIn("gemini-4-argon", retired)
        defaults = routing.load_profiles(Path(self.cli.__file__).with_name("defaults") / "profiles.toml")["profile"]
        self.assertEqual([p["id"] for p in defaults if p["model_id"] in retired], [])

    def run_cli(self, *argv):
        import contextlib
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.code = self.cli.main(["--config-dir", str(self.conf), "--cache-dir", str(self.cache), *argv])
        return json.loads(out.getvalue())

    def import_refresh(self):
        doc = self.conf.parent / "tb.json"
        doc.write_text(json.dumps(tb_import()), "utf-8")
        return self.run_cli("refresh", "--source", "tb", "--import", str(doc))

    def refresh(self, *extra):
        return self.run_cli("refresh", "--source", "tb_auto", *extra)

    def test_v175_retired_list_is_validated(self):
        ok = {"openai_codex_models": {"retired": ["a", "b"]}, "claude_models": {"retired": ["c"]}, "x": {}}
        self.assertEqual(r.retired_models(ok), {"a": "openai_codex_models", "b": "openai_codex_models", "c": "claude_models"})
        bad = [{"s": {"retired": "a"}}, {"s": {"retired": [1]}}, {"s": {"retired": [""]}}, {"s": {"retired": [" "]}},
               {"s": {"retired": ["a", "a"]}}, {"s": {"retired": ["a"]}, "t": {"retired": ["a"]}},
               {"claude_prompting_opus_5_5": {"retired": ["a"]}}]
        for sources in bad:
            with self.subTest(sources=sources), self.assertRaises(r.InputError):
                r.retired_models(sources)
        self.assertEqual(r.retired_models(__import__("bench_router.decision").decision.load_guidelines()["sources"]),
                         {"old-m": "openai_codex_models"})

    def test_v176_refresh_disables_reports_and_snapshots_the_new_config(self):
        res = self.refresh()
        self.assertEqual(res["retired"], {"status": "ok", "applied": True, "changed": [
            {"profile": "old", "model": "old-m", "source": "openai_codex_models"}]})
        self.assertEqual(self.path.read_text("utf-8"), RETIRED)  # every other byte kept, trailing comment too
        self.assertFalse({p["id"]: p for p in r.load_profiles(self.path)["profile"]}["old"]["enabled"])
        backup = self.conf / f"profiles.toml.bak-{datetime.now(timezone.utc):%Y-%m-%d}"
        self.assertEqual(backup.read_text("utf-8"), PROFILES)
        snap = json.loads((self.cache / "snapshot.json").read_text("utf-8"))
        self.assertEqual(snap["config_hash"], r.config_hash(*self.cli._config(
            __import__("argparse").Namespace(config_dir=self.conf))))
        self.assertNotIn("config_changed", [w["code"] for w in self.run_cli("status")["warnings"]])

    def test_v177_edit_keeps_crlf_comments_and_other_blocks(self):
        crlf = PROFILES.replace("\n", "\r\n")
        text, changed = r.retire_profiles(crlf, {"old-m": "openai_codex_models"})
        self.assertEqual(text, RETIRED.replace("\n", "\r\n"))
        self.assertEqual([c["profile"] for c in changed], ["old"])

    def test_v178_user_reenable_is_respected_until_the_note_goes(self):
        self.refresh()
        self.path.write_text(RETIRED.replace("false  # unbanned", "true  # unbanned"), "utf-8")
        reenabled = self.path.read_bytes()
        self.assertEqual(self.refresh()["retired"]["changed"], [])
        self.assertEqual(self.path.read_bytes(), reenabled)
        self.path.write_bytes(reenabled.replace(NOTE.encode(), b""))
        self.assertEqual([c["profile"] for c in self.refresh()["retired"]["changed"]], ["old"])
        self.assertEqual(self.path.read_text("utf-8"), RETIRED)

    def test_v179_note_for_an_old_model_is_replaced_not_inherited(self):
        text = PROFILES.replace('id = "old"\nenabled = true', NOTE + 'id = "old"\nenabled = true').replace(
            'model_id = "old-m"\nharness_id = "codex-cli"\nreasoning_effort = "high"\nconfig_revision = "r1"\n'
            'cost_tier = "medium"\ninference_local = false\ncontext_tokens = 1000\ncapabilities = []\n\n',
            'model_id = "new-m"\nharness_id = "codex-cli"\nreasoning_effort = "high"\nconfig_revision = "r1"\n'
            'cost_tier = "medium"\ninference_local = false\ncontext_tokens = 1000\ncapabilities = []\n\n', 1)
        out, changed = r.retire_profiles(text, {"new-m": "claude_models", "old-m": "openai_codex_models"})
        self.assertEqual(changed, [{"profile": "old", "model": "new-m", "source": "claude_models"}])
        self.assertEqual(out.count("# bench-router retired:"), 1)
        self.assertIn("[[profile]]\n# bench-router retired: new-m (claude_models)\nid = \"old\"\nenabled = false", out)

    def test_v180_nothing_to_do_writes_nothing(self):
        for models in ([], ["unused-m"]):
            with self.subTest(models=models):
                self.set_retired(models)
                before = self.path.stat().st_mtime_ns
                self.assertEqual(self.refresh()["retired"], {"status": "ok", "applied": True, "changed": []})
                self.assertEqual(self.path.stat().st_mtime_ns, before)
        self.assertEqual(list(self.conf.glob("profiles.toml.bak-*")), [])

    def test_v181_already_disabled_profile_is_left_alone(self):
        text =PROFILES.replace("enabled = true  # unbanned by user 2026-11-09", "enabled = false")
        self.assertEqual(r.retire_profiles(text, {"old-m": "openai_codex_models"}), (text, []))

    def test_v182_ambiguous_block_is_reported_and_snapshot_still_built(self):
        fake = PROFILES.replace('id = "old"\nenabled = true  # unbanned by user 2026-11-09\nkind = "codex"\n'
                                'executable = "codex"\nargs = []\n',
                                'id = "old"\nenabled = true  # unbanned by user 2026-11-09\nkind = "codex"\n'
                                'executable = "codex"\nargs = ["""\n[[profile]]\nenabled = true\n"""]\n')
        self.path.write_text(fake, "utf-8")
        before = self.path.read_bytes()
        res = self.refresh()
        self.assertEqual((res["retired"]["status"], res["retired"]["error"]["code"]), ("error", "validation"))
        self.assertEqual(self.path.read_bytes(), before)
        self.assertTrue((self.cache / "snapshot.json").exists())
        self.assertIn("sources", res)

    def test_v183_bundled_defaults_are_reported_not_written(self):
        import argparse
        defaults = Path(self.cli.__file__).with_name("defaults")
        mid = next(p["model_id"] for p in r.load_profiles(defaults / "profiles.toml")["profile"] if p["enabled"])
        self.set_retired([mid])
        before = sorted((p.name, p.stat().st_mtime_ns) for p in defaults.iterdir())
        res = self.cli._retire(argparse.Namespace(config_dir=defaults))
        self.assertEqual((res["status"], res["applied"]), ("ok", False))
        self.assertTrue(res["changed"] and all(c["model"] == mid for c in res["changed"]))
        self.assertEqual(sorted((p.name, p.stat().st_mtime_ns) for p in defaults.iterdir()), before)

    def test_v184_busy_config_lock_is_reported_and_refresh_continues(self):
        with self.cli._config_lock(self.conf):
            res = self.refresh()
        self.assertEqual(res["retired"]["error"]["code"], "lock")
        self.assertEqual(self.path.read_text("utf-8"), PROFILES)
        self.assertTrue((self.cache / "snapshot.json").exists())

    def test_v185_runs_on_force_and_import_refresh_and_missing_file_is_a_noop(self):
        res = self.run_cli("refresh", "--source", "tb_auto", "--force")
        self.assertEqual([c["profile"] for c in res["retired"]["changed"]], ["old"])
        self.path.write_text(PROFILES, "utf-8")
        res = self.import_refresh()
        self.assertEqual((self.code, res["status"]), (0, "ok"))
        self.assertEqual([c["profile"] for c in res["retired"]["changed"]], ["old"])
        import argparse
        self.path.unlink()
        self.assertEqual(self.cli._retire(argparse.Namespace(config_dir=self.conf)),
                         {"status": "ok", "applied": True, "changed": []})
        self.assertEqual(self.run_cli("refresh")["error"]["code"], "validation")  # _config's own error, unchanged

    def test_v186_existing_same_day_backup_is_kept_and_write_proceeds(self):
        backup = self.conf / f"profiles.toml.bak-{datetime.now(timezone.utc):%Y-%m-%d}"
        backup.write_text("earlier", "utf-8")
        self.assertEqual(len(self.refresh()["retired"]["changed"]), 1)
        self.assertEqual(backup.read_text("utf-8"), "earlier")
        self.assertEqual(self.path.read_text("utf-8"), RETIRED)

    def test_v187_profiles_discover_takes_the_config_lock(self):
        with self.cli._config_lock(self.conf), \
                mock.patch.object(d, "aa_output_prices", return_value={}), \
                mock.patch("bench_router.herdr.discover_profiles", return_value=[]):
            res = self.run_cli("profiles", "discover", "--merge")
        self.assertEqual((res["status"], res["error"]["code"]), ("conflict", "lock"))
        self.assertEqual(self.path.read_text("utf-8"), PROFILES)

    def test_v188_failed_backup_leaves_no_partial_backup(self):
        real_open = Path.open

        def partial(path, mode="r", *a, **kw):
            if ".bak-" in path.name and ("w" in mode or "x" in mode):
                f = real_open(path, mode, *a, **kw)
                f.write(b"[[prof")
                f.close()
                raise OSError(28, "No space left on device")
            return real_open(path, mode, *a, **kw)

        with mock.patch.object(Path, "open", partial):
            self.refresh()
        self.refresh()
        backup = self.conf / f"profiles.toml.bak-{datetime.now(timezone.utc):%Y-%m-%d}"
        self.assertEqual(backup.read_text("utf-8"), PROFILES)
        self.assertEqual(self.path.read_text("utf-8"), RETIRED)

    def discover(self, *argv, side_effect=None, found=()):
        from bench_router import herdr

        def run(**kw):
            if side_effect:
                side_effect()
            return list(found)
        with mock.patch.object(d, "aa_output_prices", return_value={}), \
                mock.patch.object(herdr, "discover_profiles", side_effect=run):
            return self.run_cli("profiles", "discover", *argv)

    def test_v189_discover_merge_decides_and_checks_under_the_lock(self):
        self.path.unlink()  # created by another process while discovery runs
        self.discover("--merge", side_effect=lambda: self.path.write_text(PROFILES, "utf-8"))
        self.assertEqual(self.path.read_text("utf-8"), PROFILES)
        new = r.load_profiles(self._write_tmp(pblock("fresh", "fresh-m")))["profile"]
        real = r.load_profiles

        def edited(path):  # an editor that ignores the lock saves right after the read
            out = real(path)
            Path(path).write_text(PROFILES + "\n# edited\n", "utf-8")
            return out
        with mock.patch.object(r, "load_profiles", side_effect=edited):
            res = self.discover("--merge", found=new)
        self.assertEqual((self.code, res["error"]["code"]), (2, "validation"))
        self.assertEqual(self.path.read_text("utf-8"), PROFILES + "\n# edited\n")

    def _write_tmp(self, block):
        path = self.conf.parent / "one.toml"
        path.write_text('schema_version = "2.0"\n' + block, "utf-8")
        return path

    def test_v190_block_ends_at_next_header_and_note_is_only_under_the_header(self):
        retired = {"old-m": "openai_codex_models"}
        early = pblock("old", "old-m").replace('args = []\n', '').replace('id = "old"\n', 'id = "old"\nargs = ["""\n[x]\n"""]\n')
        out, changed = r.retire_profiles('schema_version = "2.0"\n' + early, retired)
        self.assertEqual([c["profile"] for c in changed], ["old"])
        fake = pblock("old", "old-m").replace('args = []', 'args = ["""\n# bench-router retired: old-m (fake)\n"""]')
        out, changed = r.retire_profiles('schema_version = "2.0"\n' + fake, retired)
        self.assertEqual([c["profile"] for c in changed], ["old"])
        self.assertTrue(out.startswith('schema_version = "2.0"\n[[profile]]\n' + NOTE))
        sep = pblock("old", "old-m").replace("[[profile]]\n", "[[profile]] # c # rest\n")
        out, _ = r.retire_profiles(sep, retired)
        self.assertEqual(out, sep.replace("# rest\n", "# rest\n" + NOTE).replace("enabled = true", "enabled = false"))

    def test_v191_profile_that_is_not_an_array_of_tables_is_an_input_error(self):
        for text in ('profile = "x"\n', 'profile = ["x"]\n'):
            with self.subTest(text=text), self.assertRaises(r.InputError):
                r.retire_profiles(text, {"old-m": "s"})

    def test_v192_config_errors_stop_refresh_before_profiles_change(self):
        (self.conf / "aliases.toml").write_text("broken = [\n", "utf-8")
        res = self.refresh()
        self.assertEqual((self.code, res["error"]["code"]), (2, "validation"))
        self.assertEqual(self.path.read_text("utf-8"), PROFILES)

    def test_v193_retired_step_error_keeps_refresh_ok(self):
        self.set_retired(["old-m", "old-m"])
        res = self.import_refresh()
        self.assertEqual((self.code, res["status"]), (0, "ok"))
        self.assertEqual((res["retired"]["status"], res["retired"]["error"]["code"]), ("error", "validation"))
        self.assertEqual(self.path.read_text("utf-8"), PROFILES)

    def test_v194_file_changed_before_write_is_not_overwritten(self):
        real = r.retire_profiles

        def edited(text, retired):
            self.path.write_text(PROFILES + "# edited\n", "utf-8")
            return real(text, retired)
        with mock.patch.object(r, "retire_profiles", side_effect=edited):
            res = self.import_refresh()
        self.assertEqual((self.code, res["status"], res["retired"]["error"]["code"]), (0, "ok", "validation"))
        self.assertEqual(self.path.read_text("utf-8"), PROFILES + "# edited\n")
        self.assertEqual(list(self.conf.glob("profiles.toml.bak-*")), [])

    def test_v195_prompt_guidance_never_shows_the_retired_list(self):
        from bench_router import decision
        guide = decision.load_guidelines()
        items = [i for m in guide["models"] for i in decision.prompt_guidance(guide, m)["items"]]
        self.assertIn("openai_codex_models", {i["source"]["id"] for i in items})
        self.assertFalse([i for i in items if "retired" in i["source"]])

    def test_v196_symlinked_profiles_stay_a_symlink(self):
        target = self.conf.parent / "dotfiles-profiles.toml"
        target.write_text(PROFILES, "utf-8")
        self.path.unlink()
        self.path.symlink_to(target)
        self.refresh()
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(target.read_text("utf-8"), RETIRED)
        backup = self.conf / f"profiles.toml.bak-{datetime.now(timezone.utc):%Y-%m-%d}"
        self.assertEqual((backup.is_symlink(), backup.read_text("utf-8")), (False, PROFILES))


if __name__ == "__main__":
    unittest.main()
