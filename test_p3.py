"""P3 병렬 위임 V30–V34: worktree 격리, fanout, shared scratchpad, 재실행 멱등.
Shepherdr는 member마다 board task를 만드는 test_p2.FakeProjects. 실행: python3 -m unittest -v test_p3"""
import io
import json
import time
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from pathlib import Path

from bench_router import parallel as pl
from bench_router import routing as r
from bench_router import herdr as hd
from test_p0 import MAPPING, config, profile, guided_reply, guided_responses, NOW
from test_p2 import FakeProjects, which, write_result, projects_environment, cleanup_temp


@unittest.skipUnless(shutil.which("git"), "git required")
class P3(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        projects_environment(self, state.name)
        self.cwd = os.path.realpath(self.tmp.name)
        git = ["git", "-C", self.cwd, "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(git[:3] + ["init", "-q"], check=True)
        Path(self.cwd, "a.txt").write_text("a\n", "utf-8")
        subprocess.run(git + ["add", "a.txt"], check=True)
        subprocess.run(git + ["commit", "-qm", "init"], check=True)
        self.cfg = config([profile("a", kind="claude", executable="claude", args=["-m", "a"]),
                           profile("b", args=["-m", "b"])])

    def tearDown(self):
        subprocess.run(["git", "-C", self.cwd, "worktree", "prune"], capture_output=True)
        cleanup_temp(self.tmp)

    def group(self, **kw):
        task = {"schema_version": "1.0", "round": 1, "summary": "s", "prompt": "do it"}
        raw = {"schema_version": "1.0", "group_id": "g1", "cwd": self.cwd,
               "tasks": [{**task, "task_id": "t1"}, {**task, "task_id": "t2"}]}
        raw.update(kw)
        return pl.validate_group(raw)

    def group2(self, fanout=1, tasks=None, profiles=("a", "b"), **kw):
        """2.0 group: each task carries one frozen selection per fanout slot, taken in `profiles` order."""
        base = {"schema_version": "1.0", "round": 1, "summary": "s", "prompt": "do it"}
        now, entries = pl.datetime.now(pl.timezone.utc), []
        for t in tasks or [{**base, "task_id": "t1"}, {**base, "task_id": "t2"}]:
            digest = r.evaluate(r.validate_task({**t, "cwd": self.cwd}), self.cfg, MAPPING, None, [], now)["assessment_digest"]
            entries.append({"task": t, "selections": [{
                "schema_version": "2.0", "profile": pid, "assessment_digest": digest,
                "policy": {"id": "test", "version": "1"}, "reason": "test"} for pid in profiles[:fanout]]})
        return pl.validate_group({"schema_version": "2.0", "group_id": "g1", "cwd": self.cwd, **kw, "tasks": entries})

    def run_(self, g, fake, **kw):
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        return pl.run_group(g, self.cfg, MAPPING, None, [], session="default", runner=fake, which=which, **kw)

    def test_v100_legacy_worktree_recovery_checks_identity(self):
        existing = pl.worktree(self.cwd, "old", "member")
        self.assertEqual(pl.worktree(self.cwd, "old", "member"), existing)
        subprocess.run(["git", "-C", str(existing), "checkout", "-qb", "different"], check=True)
        with self.assertRaises(r.InputError):
            pl.worktree(self.cwd, "old", "member")
        other = Path(self.cwd, ".bench-router/worktrees/old/unrelated")
        other.mkdir(parents=True)
        with self.assertRaises(r.InputError):
            pl.worktree(self.cwd, "old", "unrelated")

    def test_max_parallel_cannot_exceed_admission_limit(self):
        with self.assertRaises(r.InputError):
            self.group(max_parallel=5)
        self.assertEqual(self.group(max_parallel=4)["max_parallel"], 4)

    def test_v77_guided_fanout_preflight_and_frozen_recovery(self):
        from bench_router import decision
        g = self.group(fanout=2, tasks=[{"schema_version": "1.0", "task_id": "t1", "round": 1,
                                       "summary": "Fix typo", "prompt": "Fix a typo"}])
        opts = {"host": "codex", "env": {}}
        fake = FakeProjects(on_prompt=write_result())
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        first = pl.run_group(g, self.cfg, MAPPING, None, [], dry_run=True, decision_options=opts)
        self.assertEqual(first["status"], "decision_required")
        self.assertFalse((Path(self.cwd) / ".bench-router").exists())
        responses, next_ = {}, first
        for _ in range(6):
            member = next(m for m in next_["members"] if m["status"] == "decision_required")
            packet = {"decision_request": member["decision"]["request"], "decision": member["decision"],
                      "assessment_digest": member["decision"]["request_digest"]}
            responses[member["label"]] = guided_reply(packet, "__tie__")
            next_ = pl.run_group(g, self.cfg, MAPPING, None, [], dry_run=True, decision_options=opts, responses=responses)
            if next_["status"] != "decision_required":
                break
        self.assertEqual(next_["status"], "decision_unavailable", next_)
        self.assertIn("upstream_selection_required", next_["members"][0]["decision"]["uncertainty"])
        self.assertFalse((Path(self.cwd) / ".bench-router").exists())
        assessment = decision.evaluate(g["tasks"][0], self.cfg, MAPPING, None, [], NOW,
                                       response=responses["t1-1"], **opts)
        selections = [decision.bind(assessment, pid, {"id": "team", "version": "1"}, "explicit fanout", True)
                      for pid in ("a", "b")]
        g = self.group(schema_version="2.0", tasks=[{"task": g["raw_tasks"][0], "selections": selections}])
        self.assertEqual(pl.run_group(g, self.cfg, MAPPING, None, [], dry_run=True,
                                     decision_options=opts)["status"], "selected")
        out = pl.run_group(g, self.cfg, MAPPING, None, [], session="default", runner=fake, which=which,
                           decision_options=opts)
        self.assertEqual((out["status"], [m["profile"] for m in out["members"]]), ("completed", ["a", "b"]), out)
        with patch.object(decision, "load_guidelines", side_effect=AssertionError("must reuse frozen choices")):
            again = pl.run_group(g, self.cfg, MAPPING, None, [], session="default", runner=fake, which=which,
                                 decision_options=opts)
        self.assertEqual((again["status"], len(fake.prompts)), ("completed", 2), again)

        # Upstream 4.0 selections may repeat the same profile.
        repeated = self.group(schema_version="2.0", group_id="repeat",
                              tasks=[{"task": g["raw_tasks"][0],
                                      "selections": [out["members"][0]["selection"]] * 2}])
        out = pl.run_group(repeated, self.cfg, MAPPING, None, [], session="default", runner=fake, which=which,
                           decision_options=opts)
        self.assertEqual((out["status"], [m["profile"] for m in out["members"]]), ("completed", ["a", "a"]))
        for key in ("label", "worktree"):
            self.assertEqual(len({m[key] for m in out["members"]}), 2)
        self.assertEqual(len({m["rounds"][0]["run_id"] for m in out["members"]}), 2)
        again = pl.run_group(repeated, self.cfg, MAPPING, None, [], session="default", runner=fake, which=which,
                             decision_options=opts)
        self.assertEqual((again["status"], len(fake.prompts)), ("completed", 4))

    def test_v99_group_external_selection_repeats_and_stale_preflight(self):
        from bench_router import decision
        task = {"schema_version": "1.0", "task_id": "t1", "round": 1, "summary": "s", "prompt": "do it"}
        t = r.validate_task({**task, "cwd": self.cwd})
        def evaluate(response=None):
            return decision.evaluate(t, self.cfg, MAPPING, None, [], NOW, host="codex", env={}, response=response)
        assessment = evaluate(guided_responses(evaluate(), evaluate, "__tie__"))
        selection = decision.bind(assessment, "b", {"id": "team", "version": "1"}, "repeat specialist", True)
        raw = {"schema_version": "2.0", "group_id": "external", "cwd": self.cwd,
               "tasks": [{"task": task, "selections": [selection, selection]}]}
        fake = FakeProjects(on_prompt=write_result(), profiles={p["id"]: p for p in self.cfg["profile"]})
        def run(raw, runner, which=which):
            return pl.run_group(pl.validate_group(raw), self.cfg, MAPPING, None, [], session="default",
                                runner=runner, which=which, decision_options={"host": "codex", "env": {}})
        out = run(raw, fake)
        self.assertEqual((out["status"], [m["profile"] for m in out["members"]]), ("completed", ["b", "b"]))
        self.assertEqual(len({m["rounds"][0]["run_id"] for m in out["members"]}), 2)
        self.assertEqual((run(raw, fake)["status"], len(fake.prompts)), ("completed", 2))
        no_claude = lambda name: None if name == "claude" else which(name)
        self.assertEqual(run({**raw, "group_id": "unselected-unavailable"}, fake, no_claude)["status"], "completed")
        no_codex = lambda name: None if name == "codex" else which(name)
        blocked = FakeProjects()
        out = run({**raw, "group_id": "selected-unavailable"}, blocked, no_codex)
        self.assertEqual((out["status"], blocked.prompts), ("no_eligible_profile", []))
        self.assertIn({"profile": "b", "reasons": ["executable_not_found"]}, out["members"][0]["excluded"])
        self.cfg = config([*self.cfg["profile"], profile("c")])
        stale_fake = FakeProjects()
        self.assertEqual(run({**raw, "group_id": "stale-external"}, stale_fake)["status"], "stale_assessment")
        self.assertEqual(stale_fake.prompts, [])

    def test_v40_group_v2_orchestrator_selections(self):
        task = {"schema_version": "1.0", "task_id": "t1", "round": 1, "summary": "s", "prompt": "do it"}
        context = {"schema_version": "2.0", "profiles": {p: {"metrics": {
            "cost.estimated_usd": {"value": 0.01, "unit": "usd", "source": "quote@1"}}} for p in ("a", "b")}}
        # Orchestrator는 group 수준 task(cwd=group.cwd)로 evaluate해서 digest를 얻는다
        digest = r.evaluate(r.validate_task({**task, "cwd": self.cwd}), self.cfg, MAPPING, None, [],
                            pl.datetime.now(pl.timezone.utc), context=context)["assessment_digest"]
        sel = lambda pid: {"schema_version": "2.0", "profile": pid, "assessment_digest": digest,
                           "policy": {"id": "orch-diverse", "version": "1"}, "reason": f"{pid} for diversity"}
        raw = {"schema_version": "2.0", "group_id": "g2", "cwd": self.cwd, "isolation": "shared",
               "tasks": [{"task": task, "context": context, "selections": [sel("b"), sel("a"), sel("b")]}]}
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(pl.validate_group(raw), fake)
        self.assertEqual((out["status"], out["schema_version"], out["fanout"]), ("completed", "2.0", 3), out)
        self.assertEqual([m["profile"] for m in out["members"]], ["b", "a", "b"])  # ordered execution instances
        for key in ("label", "worktree"):
            self.assertEqual(len({m[key] for m in out["members"]}), 3)
        self.assertEqual(len({m["rounds"][0]["run_id"] for m in out["members"]}), 3)
        for member in out["members"]:
            self.assertEqual((member["rounds"][0]["delivery_state"], member["rounds"][0]["reassignment"]),
                             ("activity_observed", "review_result"))
        again = self.run_(pl.validate_group(raw), fake)
        self.assertEqual((again["status"], len(fake.prompts)), ("completed", 3))
        reordered = {**raw, "tasks": [{**raw["tasks"][0], "selections": [sel("a"), sel("b"), sel("b")]}]}
        self.assertEqual(self.run_(pl.validate_group(reordered), fake)["status"], "conflict")
        self.assertEqual(len(fake.prompts), 3)
        stale_member = {**raw, "group_id": "stale-member", "tasks": [{**raw["tasks"][0],
                        "selections": [sel("b"), {**sel("b"), "assessment_digest": "0" * 64}]}]}
        stale_fake = FakeProjects(on_prompt=write_result())
        stale = self.run_(pl.validate_group(stale_member), stale_fake)
        self.assertEqual((stale["status"], stale_fake.prompts), ("stale_assessment", []))
        decision = json.loads((Path(out["members"][0]["rounds"][0]["receipt_path"]).parent / "decision.json")
                              .read_text("utf-8"))
        self.assertEqual((decision["selection"]["reason"], decision["decision_context"]["profiles"]["b"]["metrics"]
                          ["cost.estimated_usd"]["value"]), ("b for diversity", 0.01))
        # 평가 후 설정 변경 → 그룹 전체 실행 안 함
        self.cfg = config([*self.cfg["profile"], profile("c")])
        stale_fake = FakeProjects(on_prompt=write_result())
        stale = self.run_(pl.validate_group({**raw, "group_id": "g3"}), stale_fake)
        self.assertEqual((stale["status"], stale_fake.prompts), ("stale_assessment", []))
        for bad in ({**raw, "fanout": 2},
                    {**raw, "tasks": [{"task": task, "selections": [sel("a")] * 9}]},
                    {**raw, "tasks": [{"task": task, "selections":
                                       [sel("a"), {**sel("a"), "assessment_digest": "bad"}]}]},
                    {**raw, "tasks": [{"task": task, "selections": []}]}):
            with self.subTest(bad=bad), self.assertRaises(r.InputError):
                pl.validate_group(bad)

    def test_v41_partial_failure_preserves_reassignment(self):
        self.cfg["profile"][1]["args"] = ["--add-dir", "/unsupported"]
        fake = FakeProjects(on_prompt=write_result())
        g = self.group2(fanout=2, tasks=[{"schema_version": "1.0", "task_id": "t1", "round": 1,
                                        "summary": "s", "prompt": "do it"}])
        out = self.run_(g, fake)
        self.assertEqual(out["status"], "partial_failure")
        self.assertEqual([(m["status"], m["rounds"][0]["delivery_state"], m["rounds"][0]["reassignment"])
                          for m in out["members"]],
                         [("completed", "activity_observed", "review_result"),
                          ("execution_failed", "not_attempted", "safe_to_retry")])
        again = self.run_(g, fake)
        self.assertEqual((again["status"], len(fake.prompts)), ("partial_failure", 1))

    def test_v30_one_worktree_per_member(self):
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(self.group2(), fake)
        self.assertEqual(out["status"], "completed", out)
        self.assertEqual(fake.ws_cwds, [self.cwd] * len(out["members"]))
        receipt_cwds = [m["receipt_cwd"] for m in out["members"]]
        self.assertEqual(len(set(receipt_cwds)), len(out["members"]))
        self.assertTrue(all(Path(cwd).is_dir() and not (Path(cwd) / ".git").exists() for cwd in receipt_cwds))
        wts = [m["worktree"] for m in out["members"]]
        self.assertEqual(sorted(wts), sorted(t["worktree"] for t in fake.tasks.values()))
        for member in out["members"]:
            receipt = json.loads(Path(member["rounds"][0]["receipt_path"]).read_text("utf-8"))
            self.assertEqual((receipt["cwd"], receipt["repo_cwd"]), (member["receipt_cwd"], self.cwd))
        listed = subprocess.run(["git", "-C", self.cwd, "worktree", "list", "--porcelain"],
                                capture_output=True, text=True, check=True).stdout
        self.assertEqual(len([line for line in listed.splitlines() if line.startswith("worktree ")]), 1 + len(wts))
        self.assertTrue(all(Path(w, "a.txt").exists() for w in wts))
        self.assertNotIn("공용 scratchpad", fake.prompts[0])
        self.assertEqual(subprocess.run(["git", "-C", self.cwd, "status", "--porcelain"], capture_output=True,
                                        text=True).stdout, "")  # .bench-router는 exclude

    def test_v30b_herdr_tui_members_run_in_their_own_workspaces(self):
        import sys, time
        from test_p2 import FakeTui
        self.enterContext(patch.object(hd, "time", time))  # real processes need real waiting
        writer = (f"import os, sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); from test_p2 import write_result; "
                  "from types import SimpleNamespace; write_result()(SimpleNamespace(worktree_of=lambda _: os.getcwd()), sys.argv[1])")
        base = {"schema_version": "1.0", "round": 1, "summary": "s", "prompt": "do it", "execution": "headless"}
        fake = FakeTui()
        with patch.object(hd, "headless_argv", return_value=[sys.executable, "-c", writer]):
            out = self.run_(self.group2(tasks=[{**base, "task_id": "t1"}, {**base, "task_id": "t2"}]), fake,
                            backend=hd.TUI_BACKEND)
        self.assertEqual(out["status"], "completed", out)
        receipts = [json.loads(Path(m["rounds"][0]["receipt_path"]).read_text("utf-8")) for m in out["members"]]
        self.assertEqual({x["backend"] for x in receipts}, {hd.TUI_BACKEND})
        self.assertEqual(sorted(fake.ws_closed), sorted(x["workspace_id"] for x in receipts))  # one each, all closed
        self.assertEqual(len({x["worktree"] for x in receipts}), 2)

    def test_v30_recovery_keeps_saved_runner(self):
        g, fake = self.group2(), FakeProjects(on_prompt=write_result())
        self.run_(g, fake)
        out = self.run_(g, fake, backend=hd.EXTERNAL_BACKEND)
        self.assertEqual((out["status"], out["warnings"][0]["code"], len(fake.prompts)), ("conflict", "runner_conflict", 2))

    def test_v30_dry_run_reports_receipt_cwds_without_creating_them(self):
        out = self.run_(self.group2(), FakeProjects(), dry_run=True)
        self.assertEqual(out["status"], "selected")
        self.assertTrue(all(m["worktree"] is None and m["branch"] is None and "receipt_cwd" in m for m in out["members"]))
        self.assertFalse((Path(self.cwd) / ".bench-router").exists())

    def test_v31_fanout_distinct_profiles(self):
        one = [{"schema_version": "1.0", "task_id": "t1", "round": 1, "summary": "s", "prompt": "p"}]
        out = self.run_(self.group2(fanout=2, tasks=one), FakeProjects(on_prompt=write_result()))
        self.assertEqual(out["status"], "completed", out)
        self.assertEqual(sorted(m["profile"] for m in out["members"]), ["a", "b"])

    def test_v32_shared_scratchpad(self):
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(self.group2(isolation="shared"), fake)
        self.assertEqual(out["status"], "completed", out)
        shared = out["shared_dir"]
        self.assertTrue(any(f"{shared}/t1-1.md" in p for p in fake.prompts))

    def test_v34_rerun_does_not_resend(self):
        g = self.group2(isolation="shared")
        fake = FakeProjects(on_prompt=write_result())
        self.run_(g, fake)
        sent = len(fake.prompts)
        out = self.run_(g, fake)
        self.assertEqual(out["status"], "completed", out)
        self.assertEqual(len(fake.prompts), sent)

    def test_wait_zero_starts_members_then_rerun_collects(self):
        g = self.group2(isolation="shared")
        fake = FakeProjects(on_prompt=write_result())
        out = self.run_(g, fake, wait_ms=0)  # every member submitted, nobody waited on
        self.assertEqual([m["rounds"][0]["status"] for m in out["members"]], ["timed_out", "timed_out"], out)
        self.assertEqual(out["status"], "partial_failure")
        for member in out["members"]:
            self.assertEqual((member["rounds"][0]["delivery_state"], member["rounds"][0]["reassignment"]),
                             ("submission_attempted", "collect_first"))
        again = self.run_(g, fake)
        self.assertEqual((again["status"], len(fake.prompts)), ("completed", 2), again)

    def test_group_validation(self):
        for bad in ({"isolation": "open"}, {"fanout": 0},
                    {"tasks": [{"schema_version": "1.0", "task_id": "x", "round": 1, "summary": "s", "prompt": "p",
                                "cwd": self.cwd}]}):
            with self.assertRaises(r.InputError):
                self.group(**bad)
        t = {"schema_version": "1.0", "task_id": "x", "round": 1, "summary": "s", "prompt": "p"}
        with self.assertRaises(r.InputError):
            self.group(tasks=[t, t])
        sel = {"schema_version": "2.0", "profile": "a", "assessment_digest": "0" * 64,
               "policy": {"id": "repeat", "version": "1"}, "reason": "repeat one profile"}
        entries = [{"task": {**t, "task_id": f"t{i}"}, "selections": [sel] * n}
                   for i, n in enumerate((8, 8, 1))]
        self.assertEqual(self.group(schema_version="2.0", tasks=entries[:2])["fanout"], 8)
        with self.assertRaisesRegex(r.InputError, "total agents"):
            self.group(schema_version="2.0", tasks=entries)
        forked = {**entries[2], "fork_from": {"cwd": self.cwd, "run_id": "r1"}}
        self.assertEqual(self.group(schema_version="2.0", tasks=[forked, entries[0]])["forks"], [(self.cwd, "r1"), None])
        for bad in ({"cwd": self.cwd}, {"cwd": self.cwd, "run_id": ""}, "r1"):
            with self.assertRaisesRegex(r.InputError, "fork_from"):
                self.group(schema_version="2.0", tasks=[{**entries[2], "fork_from": bad}])

    def test_v36_board_members_are_not_told_to_leave_work_uncommitted(self):
        # Shepherdr's ready refuses a worktree with uncommitted changes, so only Herdr-free members keep theirs uncommitted.
        g, m = {"group_id": "g", "isolation": "isolated"}, {"label": "a"}
        self.assertIn("커밋하지 말고", pl.collab_text(g, m, ["a"], "/s", board=False))
        self.assertNotIn("커밋하지", pl.collab_text(g, m, ["a"], "/s", board=True))

    def test_v35_prune_removes_only_merged_clean_router_worktrees(self):
        git = ["git", "-C", self.cwd, "-c", "user.name=t", "-c", "user.email=t@t"]
        pl.prepare_repo(self.cwd)
        base = Path(self.cwd, ".bench-router", "worktrees")
        def add(branch, rel):
            subprocess.run(git + ["worktree", "add", "-q", "-b", branch, str(base / rel), "HEAD"], check=True)
            return base / rel
        merged, outer = add("br/g/merged", "g/merged"), add("br/g/outer", "g/outer")
        inner = add("br/g/inner", "g/outer/.bench-router/worktrees/x/y")  # 예전 layout의 중첩 worktree
        dirty = add("br/g/dirty", "g/dirty")
        (dirty / "a.txt").write_text("changed\n", "utf-8")
        ahead = add("br/g/ahead", "g/ahead")
        (ahead / "b.txt").write_text("b\n", "utf-8")
        subprocess.run(["git", "-C", str(ahead), "-c", "user.name=t", "-c", "user.email=t@t", "add", "b.txt"], check=True)
        subprocess.run(["git", "-C", str(ahead), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "b"], check=True)
        squash = add("br/g/squash", "g/squash")  # 같은 내용을 HEAD에 squash로 넣은 브랜치
        for repo in (squash, Path(self.cwd)):
            (repo / "c.txt").write_text("c\n", "utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "c.txt"], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", f"c {repo.name}"], check=True)
        rebased = add("br/g/rebased", "g/rebased")  # rebase로 HEAD에 들어간 뒤 HEAD가 같은 줄을 더 고친 브랜치
        for repo, text, msg in ((rebased, "d\n", "d"), (Path(self.cwd), "d\n", "d rebased"), (Path(self.cwd), "d2\n", "d2")):
            (repo / "d.txt").write_text(text, "utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "d.txt"], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg], check=True)
        receipt = add("br/g/receipt", "g/receipt")
        (receipt / ".bench-router/runs/r1").mkdir(parents=True)
        (receipt / ".bench-router/runs/r1/receipt.json").write_text('{"status": "completed"}', "utf-8")
        human = add("feature/mine", "human")  # router가 만들지 않은 브랜치는 건드리지 않는다
        later = pl.time.time() + 2 * pl.PRUNE_MIN_AGE_S

        self.assertEqual(pl.prune(self.cwd)["removed"], [])  # 갓 만든 worktree는 recent
        dry = pl.prune(self.cwd, dry_run=True, now=later)
        self.assertTrue(merged.exists())
        res = pl.prune(self.cwd, now=later)
        self.assertEqual(dry["removed"], res["removed"])
        self.assertEqual({x["branch"] for x in res["removed"]}, {"br/g/merged", "br/g/inner", "br/g/outer", "br/g/squash", "br/g/rebased"})
        self.assertEqual({x["branch"]: x["reason"] for x in res["kept"]},
                         {"br/g/dirty": "uncommitted changes", "br/g/ahead": "commits not in HEAD",
                          "br/g/receipt": "holds run receipts"})
        self.assertFalse(merged.exists() or outer.exists() or inner.exists())
        self.assertTrue(dirty.exists() and ahead.exists() and human.exists())
        branches = subprocess.run(git + ["branch", "--format=%(refname:short)"], capture_output=True, text=True).stdout.split()
        self.assertNotIn("br/g/merged", branches)
        self.assertNotIn("br/g/squash", branches)
        self.assertIn("br/g/ahead", branches)

        run = Path(self.cwd, ".bench-router/runs/live")  # 저장소에 끝나지 않은 run이 있으면 아무것도 지우지 않는다
        run.mkdir(parents=True)
        (run / "receipt.json").write_text('{"status": "submission_attempted"}', "utf-8")
        (dirty / "a.txt").write_text("a\n", "utf-8")
        self.assertEqual(pl.prune(self.cwd, now=later)["status"], "skipped")
        self.assertTrue(dirty.exists())

    def test_v263_prune_keeps_foreign_br_worktrees_and_sees_open_runs_from_any_cwd(self):
        git = ["git", "-C", self.cwd, "-c", "user.name=t", "-c", "user.email=t@t"]
        pl.prepare_repo(self.cwd)
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        mine = Path(os.path.realpath(outside.name), "mine")  # a person's own worktree that happens to be named br/...
        run_id = "11111111-1111-1111-1111-111111111111"
        run_wt = Path(self.cwd, ".bench-router/worktrees/runs", run_id)
        for branch, path in (("br/my-feature", mine), (f"br/{run_id}", run_wt)):
            subprocess.run(git + ["worktree", "add", "-q", "-b", branch, str(path), "HEAD"], check=True)
        later = pl.time.time() + 2 * pl.PRUNE_MIN_AGE_S
        receipt = Path(self.cwd, ".bench-router/runs", run_id, "receipt.json")
        receipt.parent.mkdir(parents=True)
        receipt.write_text('{"status": "timed_out"}', "utf-8")
        sub = Path(self.cwd, "sub")
        sub.mkdir()
        for cwd in (self.cwd, str(sub), str(mine)):  # the open run is seen from a subfolder and another checkout
            self.assertEqual(pl.prune(cwd, now=later)["status"], "skipped", cwd)
        receipt.write_text('{"status": "completed"}', "utf-8")
        res = pl.prune(str(sub), now=later)
        self.assertEqual([x["branch"] for x in res["removed"]], [f"br/{run_id}"])
        self.assertTrue(mine.exists() and not run_wt.exists())

    def dispatch(self, fake, task_id="r1"):
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        t = r.validate_task({"schema_version": "1.0", "task_id": task_id, "round": 1, "cwd": self.cwd,
                             "summary": "s", "prompt": "do it", "constraints": {"timeout_ms": 5000}})
        return hd.dispatch(t, self.cfg, MAPPING, None, [], runner=fake, which=which,
                           profile_id="b", selection_mode="orchestrator_pinned"), t

    def test_v245_old_settled_run_is_slimmed_and_still_answers(self):
        fake = FakeProjects(on_prompt=write_result())
        out, t = self.dispatch(fake)
        self.assertEqual(out["status"], "completed", out)
        rd = Path(self.cwd, ".bench-router", "runs", out["run_id"])
        member = Path(self.cwd, ".bench-router", "groups", "g", "members", "m", ".bench-router", "runs", out["run_id"])
        shutil.copytree(rd, member)
        before = {p: p.read_bytes() for p in [*rd.iterdir(), *member.iterdir()]}
        later = time.time() + 2 * 86400
        dry = pl.prune_runs(self.cwd, 1, dry_run=True, now=later)
        self.assertEqual(len(dry["runs"]), 2)
        self.assertGreater(dry["bytes_freed"], 0)
        self.assertEqual({p: p.read_bytes() for p in before}, before)  # --dry-run changes nothing
        self.assertEqual(pl.prune_runs(self.cwd, 3, now=later)["runs"], [])  # recent: untouched
        res = pl.prune_runs(self.cwd, 1, now=later)
        self.assertEqual(res["bytes_freed"], dry["bytes_freed"])
        for d in (rd, member):
            self.assertNotIn("assessment", json.loads((d / "decision.json").read_text("utf-8")))
            for name in ("receipt.json", "result.md", "result.json", "input.txt"):
                self.assertEqual((d / name).read_bytes(), before[d / name])
        self.assertEqual(pl.prune_runs(self.cwd, 1, now=later)["runs"], [])  # idempotent
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "completed")
        self.assertEqual(hd.feedback(self.cwd, out["run_id"], "success")["status"], "recorded")
        again = hd.dispatch(t, self.cfg, MAPPING, None, [], runner=fake, which=which,
                            profile_id="b", selection_mode="orchestrator_pinned")
        self.assertEqual((again["status"], again["run_id"], again["reused_receipt"]), ("completed", out["run_id"], True))
        self.assertEqual(len(fake.prompts), 1)

    def test_v246_unsettled_or_admitted_run_is_untouched(self):
        from bench_router import coordination as co
        fake = FakeProjects(after_status="working")
        out, _ = self.dispatch(fake)
        self.assertEqual(out["status"], "timed_out", out)
        snap = lambda: {p: p.read_bytes() for p in Path(self.cwd, ".bench-router", "runs").rglob("*") if p.is_file()}
        later, before = time.time() + 9 * 86400, snap()
        self.assertEqual(pl.prune_runs(self.cwd, 1, now=later)["runs"], [])  # unsettled
        self.assertEqual(snap(), before)
        fake.gone = True
        self.assertEqual(hd.collect_run(self.cwd, out["run_id"], 0, runner=fake)["status"], "execution_failed")
        self.assertTrue(co.load(out["coordination_key"])["active"])  # settled, still admitted
        before = snap()
        self.assertEqual(pl.prune_runs(self.cwd, 1, now=later)["runs"], [])
        self.assertEqual(snap(), before)

    def test_v247_days_must_be_a_positive_integer(self):
        from bench_router import cli
        for bad in ("0", "-1", "1.5", "x"):
            with redirect_stdout(io.StringIO()) as buf:
                self.assertEqual(cli.main(["prune", "--cwd", self.cwd, "--runs-older-than", bad]), 2, bad)
            self.assertIn("positive integer", buf.getvalue())
        with redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(cli.main(["prune", "--cwd", self.cwd, "--runs-older-than", "7", "--dry-run"]), 0)
        self.assertEqual(json.loads(buf.getvalue())["runs"], [])


if __name__ == "__main__":
    unittest.main()
