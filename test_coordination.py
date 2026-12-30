"""Projects integration: admission, replay, uncertainty, identity and acceptance."""
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from bench_router import cli, coordination as co, herdr, routing as r
from test_p0 import MAPPING, config, profile
from test_p2 import (FakeProjects, FakeSessionProjects, cleanup_temp, git_repo, headless_cli,
                     projects_environment, which, write_result)


class CoordinationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(cleanup_temp, self.tmp)
        self.base = Path(self.tmp.name)
        self.project = projects_environment(self, self.base)
        self.cwd = self.base / "work"
        self.cwd.mkdir()
        git_repo(self.cwd)
        self.cfg = config([profile("review")])

    def task(self, **kw):
        return r.validate_task({"schema_version": "1.0", "task_id": "one", "round": 1, "cwd": str(self.cwd),
                                "summary": "review", "prompt": "Review supplied content",
                                "constraints": {"timeout_ms": 5000}, **kw})

    def run_(self, fake, t=None):
        fake.profiles = {p["id"]: p for p in self.cfg["profile"]}
        return herdr.dispatch(t or self.task(), self.cfg, MAPPING, None, [], runner=fake, which=which,
                              profile_id="review", selection_mode="orchestrator_pinned")

    def test_v44_repeat_observes_and_backend_is_immutable(self):
        fake = FakeProjects(on_prompt=write_result())
        first = self.run_(fake)
        self.assertEqual(self.run_(fake)["run_id"], first["run_id"])
        self.assertEqual(len(fake.prompts), 1)
        self.assertEqual(self.run_(fake, self.task(prompt="changed"))["status"], "conflict")
        with self.assertRaises(co.Conflict):
            co.reserve(self.task(), "legacy", {})
        self.assertEqual(co.inspect()["records"][0]["backend"], herdr.BACKEND)

    def test_v46_uncertain_initial_submission_never_retries(self):
        fake = FakeProjects()
        fake.add_error = "lost response"
        first = self.run_(fake)
        self.assertEqual((first["status"], first["thread_id"]), ("delivery_uncertain", None))
        self.assertEqual(self.run_(fake)["status"], "delivery_uncertain")
        self.assertEqual(len(fake.prompts), 0)
        self.assertEqual(len(fake.adds), 1)
        self.assertTrue(co.load(first["coordination_key"])["active"])

    def test_v47_core_upgrade_keeps_existing_task_observable(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        fake.core_version = "hc 0.1.19"
        fake.status = "idle"
        write_result()(fake, fake.prompts[0])
        self.assertEqual(herdr.collect_run(str(self.cwd), out["run_id"], 0, runner=fake)["status"], "completed")
        self.assertFalse(co.load(out["coordination_key"])["active"])
        self.assertEqual(len(fake.prompts), 1)

    def test_v48_global_limit_and_workspace_writer_exclusion(self):
        for i in range(4):
            cwd = self.base / f"work-{i}"
            cwd.mkdir()
            git_repo(cwd)
            out = self.run_(FakeProjects(after_status="working"), self.task(cwd=str(cwd)))
            self.assertEqual(out["status"], "timed_out")
        self.assertEqual(co.inspect()["active"], 4)
        fake = FakeProjects()
        self.assertEqual(self.run_(fake)["status"], "conflict")
        self.assertEqual(fake.adds, [])  # binding check only

    def test_v49_completion_and_acceptance_are_separate(self):
        out = self.run_(FakeProjects(on_prompt=write_result()))
        rec = co.load(out["coordination_key"])
        self.assertEqual(rec["acceptance"]["decision"], "withheld")
        with self.assertRaises(co.Conflict):
            co.feedback(rec["key"], "0" * 64, "accepted", "verified")
        self.assertEqual(co.feedback(rec["key"], rec["request_hash"], "accepted", "verified")["acceptance"]["decision"], "accepted")

    def test_v50_failed_worker_holds_slot_until_inspected(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        fake.gone = True
        self.assertEqual(herdr.collect_run(str(self.cwd), out["run_id"], 0, runner=fake)["status"], "execution_failed")
        self.assertTrue(co.load(out["coordination_key"])["active"])
        co.resolve(out["coordination_key"], "worker stopped; partial effects inspected")
        self.assertEqual(co.inspect()["active"], 0)

    def test_v262_release_settles_a_board_run_whose_card_was_never_added(self):
        fake = FakeProjects(after_status="working")
        def refused(cmd, **kw):  # the board rejects the add and creates nothing
            if cmd[:2] == [herdr.PROJECTS_BIN, "add"]:
                return subprocess.CompletedProcess(cmd, 2, "", "herdr-task add: error: unknown model")
            return fake(cmd, **kw)
        out = self.run_(refused)
        self.assertEqual(out["status"], "delivery_uncertain")
        co.resolve(out["coordination_key"], "no card exists; nothing started")
        rc = herdr.load_receipt(str(self.cwd), out["run_id"])
        self.assertEqual((rc["status"], rc["process_exited"]), ("execution_failed", True))
        self.assertIn("no card exists", rc["last_observation"]["note"])
        self.assertEqual(co.inspect()["active"], 0)
        self.assertNotEqual(self.run_(fake, self.task(round=2))["status"], "conflict")  # the folder is usable again

    def test_v280_release_frees_the_slot_when_the_receipt_or_folder_is_gone(self):
        def refused(cmd, **kw):
            if cmd[:2] == [herdr.PROJECTS_BIN, "add"]:
                return subprocess.CompletedProcess(cmd, 2, "", "herdr-task add: error: unknown model")
            return FakeProjects()(cmd, **kw)
        for name, lost in (("a", lambda cwd, out: Path(out["receipt_path"]).unlink()), ("b", lambda cwd, out: shutil.rmtree(cwd))):
            with self.subTest(name):
                cwd = self.base / name
                cwd.mkdir()
                git_repo(cwd)
                out = self.run_(refused, self.task(cwd=str(cwd)))
                self.assertEqual((out["status"], co.inspect()["active"]), ("delivery_uncertain", 1))
                lost(cwd, out)
                co.resolve(out["coordination_key"], "folder deleted; nothing runs")
                self.assertEqual(co.inspect()["active"], 0)

    def test_v51_crash_before_receipt_does_not_launch(self):
        co.reserve(self.task(), herdr.BACKEND, herdr.project_binding(runner=FakeProjects()))
        fake = FakeProjects()
        self.assertEqual(self.run_(fake)["status"], "conflict")
        self.assertEqual(fake.calls, [["--version"], ["--help"], ["hc", "--version"], ["hc", "server", "status"]])  # binding only; nothing added

    def test_v51a_error_before_receipt_releases_admission(self):
        with self.assertRaises(r.InputError):
            self.run_(FakeProjects(), self.task(prompt="x" * (150 * 1024)))
        self.assertEqual(co.inspect()["active"], 0)
        self.assertNotEqual(self.run_(FakeProjects())["status"], "conflict")

    def test_v51b_binding_failure_settles_receipt(self):
        fake = FakeProjects()
        real = herdr.project_binding
        calls = []
        def flaky(*a, **kw):
            calls.append(1)
            if len(calls) == 3:  # the pre-submission recheck
                raise r.InputError("herdr-projects timed out")
            return real(*a, **kw)
        with patch.object(herdr, "project_binding", flaky):
            out = self.run_(fake)
        self.assertEqual(out["status"], "execution_failed")
        self.assertEqual(fake.adds, [])
        self.assertNotEqual(self.run_(FakeProjects(), self.task(task_id="two"))["status"], "conflict")

    def test_v52_same_key_lock_and_parent_workspace_exclusion(self):
        with co.operation(co.key_for(self.task())):
            self.assertEqual(self.run_(FakeProjects())["status"], "conflict")
        self.run_(FakeProjects(after_status="working"))
        child = self.cwd / "child"
        child.mkdir()
        fake = FakeProjects()
        self.assertEqual(self.run_(fake, self.task(cwd=str(child)))["status"], "conflict")
        self.assertEqual(fake.adds, [])  # binding check only

    def test_v53_cli_status_and_release_require_confirmation(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli.main(["coordination", "status"]), 0)
        self.assertEqual(json.loads(output.getvalue())["active"], 0)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["coordination", "release", "--key", "0" * 64, "--note", "inspect"]), 2)

    def test_v54_concurrent_admission_is_bounded(self):
        tasks = []
        for i in range(8):
            cwd = self.base / f"independent-{i}"
            cwd.mkdir()
            tasks.append(self.task(cwd=str(cwd)))
        def admit(t):
            try:
                co.reserve(t, "projects", {})
                return True
            except co.Conflict:
                return False
        with ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(pool.map(admit, tasks)), 4)
        self.assertEqual(co.inspect()["active"], 4)

    def test_v55_identity_and_stale_state_fail_closed(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        write_result()(fake, fake.prompts[0])
        fake.status = "idle"
        for rows, details in (({"title": "br-other"}, {}), ({"key": "repo#9"}, {}), ({}, {"agent": "other"}),
                              ({}, {"worktree": None}), ({}, {"id": 9})):
            fake.updates, fake.detail_updates = rows, details
            self.assertEqual(herdr.collect_run(str(self.cwd), out["run_id"], 0, runner=fake)["status"], "delivery_uncertain")
            self.assertTrue(co.load(out["coordination_key"])["active"])
        fake.updates, fake.detail_updates = {}, {}
        self.assertEqual(herdr.collect_run(str(self.cwd), out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v57_collect_uses_recorded_session(self):
        fake = FakeProjects(after_status="working")
        out = self.run_(fake)
        with self.assertRaises(r.InputError):
            herdr.collect_run(str(self.cwd), out["run_id"], 0, "other-session", runner=fake)
        fake.status = "idle"
        write_result()(fake, fake.prompts[0])
        self.assertEqual(herdr.collect_run(str(self.cwd), out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v58_pending_brief_cannot_complete_from_a_report(self):
        fake = FakeProjects(on_prompt=write_result())
        fake.updates = {"state": "queued", "status": "queued"}
        out = self.run_(fake)
        self.assertEqual(out["status"], "timed_out")
        self.assertIsNone(out["result_path"])
        fake.updates = {}
        self.assertEqual(herdr.collect_run(str(self.cwd), out["run_id"], 0, runner=fake)["status"], "completed")

    def test_v59_cli_route_and_collect_use_projects(self):
        task_file = self.base / "task.json"
        task_file.write_text(json.dumps({"schema_version": "1.0", **self.task()}), "utf-8")
        fake = FakeProjects(on_prompt=write_result(), profiles={"review": self.cfg["profile"][0]})
        call = herdr.project_call
        with patch.object(cli, "_config", return_value=(self.cfg, MAPPING)), \
             patch.object(r, "load_snapshot", return_value=(None, [])), \
             patch.object(herdr, "project_call", side_effect=lambda argv, runner=None, raw=False, **kw: call(argv, fake, raw, **kw)):
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(cli.main(["route", "--task", str(task_file), "--profile", "review"]), 0, output.getvalue())
            run = json.loads(output.getvalue())
            self.assertEqual(run["thread_id"], "repo#1")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["collect", "--cwd", str(self.cwd), "--run-id", run["run_id"]]), 0)

    def test_v60_headless_stop_acknowledgment_retains_admission_until_worker_exit(self):
        fake = FakeSessionProjects(after_status="working")
        fake.acknowledge_kill = True
        with patch.dict(os.environ, {"HC_SESSION": "default"}):
            out = self.run_(fake, self.task(execution="headless"))
        run_id, key = out["run_id"], out["coordination_key"]
        stopped = herdr.stop_run(str(self.cwd), run_id, runner=fake)
        self.assertEqual((stopped["status"], fake.panes[out["thread_id"]]["state"]), ("stop_sent", "live"))

        herdr.collect_run(str(self.cwd), run_id, 0, runner=fake)
        still_running = herdr.load_receipt(str(self.cwd), run_id)
        held_after_ack = co.load(key)["active"]

        del fake.panes[out["thread_id"]]
        headless_cli(exit_code=143, result=False)(fake, fake.runs[0])
        confirmed = herdr.collect_run(str(self.cwd), run_id, 0, runner=fake)
        self.assertEqual((bool(still_running.get("process_exited")), held_after_ack,
                          confirmed["status"], co.load(key)["active"]),
                         (False, True, "execution_failed", False))

    def test_v248_prune_removes_only_old_inactive_records_and_keeps_locks(self):
        old = self.run_(FakeProjects(on_prompt=write_result()))
        new = self.run_(FakeProjects(on_prompt=write_result()), self.task(task_id="two"))
        held = co.reserve(self.task(task_id="three"), herdr.BACKEND, {})[0]
        with co.operation(old["coordination_key"]):
            pass  # leaves a .lock file beside the record
        d = co.directory()
        rec = co.load(old["coordination_key"])
        rec["updated_at"] = "2000-01-01T00:00:00+00:00"
        (d / f"{rec['key']}.json").write_text(json.dumps(rec), "utf-8")
        held["updated_at"] = rec["updated_at"]
        (d / f"{held['key']}.json").write_text(json.dumps(held), "utf-8")
        files = sorted(p.name for p in d.iterdir())
        with redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(cli.main(["coordination", "prune", "--older-than", "30", "--dry-run"]), 0)
        self.assertEqual(json.loads(buf.getvalue())["removed"], [old["coordination_key"]])
        self.assertEqual(sorted(p.name for p in d.iterdir()), files)
        self.assertEqual(co.prune(30)["removed"], [old["coordination_key"]])
        self.assertEqual(sorted(p.name for p in d.iterdir()), [f for f in files if f != f"{old['coordination_key']}.json"])
        self.assertTrue((d / f"{old['coordination_key']}.lock").exists())
        self.assertEqual({x["key"] for x in co.inspect()["records"]}, {new["coordination_key"], held["key"]})
        for bad in (["--older-than", "0"], []):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["coordination", "prune", *bad]), 2)


if __name__ == "__main__":
    unittest.main()
