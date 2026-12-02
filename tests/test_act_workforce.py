"""Synthetic-only tests: no network access or real legal authorities."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from contract_reasoner import act_workforce as wf
from contract_reasoner import auto_continue


class ActWorkforceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "input"
        self.root.mkdir()
        self.output = self.base / "output"
        self.catalog = self.base / "catalog.json"
        (self.root / "fiction.txt").write_text("This is fictional legislation for a test.")
        self.draft = {"summary": "Fictional issue", "findings": ["A synthetic finding"],
                      "uncertainties": ["Not reviewed"], "review_actions": ["Verify source"]}

    def act(self, aid, roles=None, count=1):
        return {"enabled": True, "id": aid, "title": "Fictional Act", "citation": "TEST ONLY",
                "jurisdiction": "Fictionland", "version_date": "2023-12-31",
                "roles": roles or ["source_audit", "exceptions"],
                "provisions": [{"id": f"p{i}", "label": f"Fictional s. {i}",
                    "text_path": "fiction.txt", "source_url": "https://example.org/fiction",
                    "rights_confirmed": True, "ai_input_permitted": True, "rights_note": "Synthetic test"}
                    for i in range(count)]}

    def save(self, acts):
        self.catalog.write_text(json.dumps({"schema": "contract-act-catalog-v1", "acts": acts}))

    def cycle(self, **kwargs):
        return wf.process_cycle(self.catalog, self.root, self.output, **kwargs)

    def settings(self, **kwargs):
        return {"allow_send_data": True, "endpoint": "https://example.org/api", "model": "fake", **kwargs}

    def test_empty_disabled_and_plan_never_call_provider(self):
        for acts in ([], [{"enabled": False}], [self.act("first")]):
            self.save(acts)
            with patch.object(wf, "request_role") as request:
                result = self.cycle(workers=200)
                request.assert_not_called()
            self.assertEqual(result["requests_attempted"], 0)
            self.assertFalse(result["sending_enabled"])
            self.assertEqual(len(result["acts"]), int(bool(acts and acts[0].get("enabled"))))
            if result["acts"]:
                self.assertEqual(result["acts"][0]["pending"], 2)
            self.assertIn("not legal advice", result["notice"])

    def test_order_budget_resumption_and_distinct_roles(self):
        self.save([self.act("first", count=2), self.act("second", roles=["drafting"])])
        calls = []
        def request(task, endpoint, model, api_key):
            calls.append((task["act"]["id"], task["provision_id"], task["role"]))
            return self.draft
        kwargs = self.settings(workers=4, max_requests=2)
        with patch.object(wf, "request_role", side_effect=request):
            first = self.cycle(**kwargs)
            self.assertEqual(first["requests_attempted"], 2)
            self.assertEqual(first["acts"][0]["draft_created"], 2)
            self.assertEqual(first["acts"][1]["pending"], 1)
            second = self.cycle(**kwargs)
            self.assertEqual(second["acts"][0]["status"], "draft_complete")
            self.assertEqual(second["acts"][1]["pending"], 1)
            third = self.cycle(**kwargs)
            self.assertEqual(third["acts"][1]["status"], "draft_complete")
            self.assertEqual(self.cycle(**kwargs)["requests_attempted"], 0)
        self.assertEqual(len(calls), 5)
        self.assertTrue(all(call[0] == "first" for call in calls[:4]))
        self.assertEqual(calls[4], ("second", "p0", "drafting"))
        self.assertEqual({call[2] for call in calls[:2]}, {"source_audit", "exceptions"})
        saved = json.loads(next((self.output / "drafts" / "first").glob("*.json")).read_text())
        self.assertEqual(saved["review_status"], "draft")
        self.assertEqual(saved["act"]["citation"], "TEST ONLY")
        self.assertNotIn("source_text_untrusted", saved)
        self.assertNotIn("This is fictional legislation", json.dumps(saved))
        self.assertEqual(saved["result"], self.draft)

    def test_may_advance_to_next_act_in_same_cycle(self):
        self.save([self.act("first", roles=["source_audit"]), self.act("second", roles=["drafting"])])
        with patch.object(wf, "request_role", return_value=self.draft) as request:
            result = self.cycle(**self.settings(max_requests=2))
        self.assertEqual(request.call_count, 2)
        self.assertTrue(all(act["status"] == "draft_complete" for act in result["acts"]))

    def test_error_blocks_next_act_and_retry_is_explicit(self):
        self.save([self.act("first", roles=["source_audit", "exceptions"]), self.act("next", roles=["drafting"])])
        def failed(task, *args):
            if task["role"] == "exceptions":
                raise RuntimeError("secret provider text")
            return self.draft
        kwargs = self.settings()
        with patch.object(wf, "request_role", side_effect=failed) as request:
            first = self.cycle(**kwargs)
            self.assertEqual(first["acts"][0]["status"], "blocked_error")
            self.assertEqual(first["acts"][1]["pending"], 1)
            self.assertEqual(self.cycle(**kwargs)["requests_attempted"], 0)
            self.assertEqual(request.call_count, 2)
        error_path = next((self.output / "drafts" / "first").glob("*.error.json"))
        self.assertNotIn("secret", error_path.read_text())
        with patch.object(wf, "request_role", return_value=self.draft) as request:
            retried = self.cycle(retry_errors=True, **kwargs)
            self.assertEqual(request.call_count, 2)
        self.assertFalse(error_path.exists())
        self.assertEqual(retried["acts"][1]["status"], "draft_complete")

    def test_corrupted_draft_blocks_advancement_and_is_never_overwritten(self):
        self.save([self.act("first", roles=["source_audit"]), self.act("second", roles=["drafting"])])
        with patch.object(wf, "request_role", return_value=self.draft):
            self.cycle(**self.settings(max_requests=1))
            path = next((self.output / "drafts" / "first").glob("*.json"))
            path.write_text("manual edit")
            report = self.cycle(**self.settings(retry_errors=True))
        self.assertEqual(report["acts"][0]["invalid_artifacts"], 1)
        self.assertEqual(report["acts"][0]["status"], "blocked_error")
        self.assertEqual(report["acts"][1]["pending"], 1)
        self.assertEqual(path.read_text(), "manual edit")

    def test_valid_shape_edit_is_detected_and_blocks_progress(self):
        self.save([self.act("first", roles=["source_audit"]), self.act("second", roles=["drafting"])])
        with patch.object(wf, "request_role", return_value=self.draft):
            self.cycle(**self.settings(max_requests=1))
            path = next((self.output / "drafts" / "first").glob("*.json"))
            contents = json.loads(path.read_text())
            contents["result"]["summary"] = "Modified but still valid-shaped"
            path.write_text(json.dumps(contents))
            result = self.cycle(**self.settings())
        self.assertEqual(result["acts"][0]["invalid_artifacts"], 1)
        self.assertEqual(result["acts"][1]["pending"], 1)
        self.assertEqual(json.loads(path.read_text())["result"]["summary"], "Modified but still valid-shaped")

    def test_input_change_creates_new_fingerprints_without_overwriting_old(self):
        self.save([self.act("first", roles=["drafting"])])
        with patch.object(wf, "request_role", return_value=self.draft) as request:
            self.cycle(**self.settings())
            old_path = next((self.output / "drafts" / "first").glob("*.json"))
            old = old_path.read_text()
            (self.root / "fiction.txt").write_text("Different synthetic text")
            self.cycle(**self.settings())
            self.assertEqual(request.call_count, 2)
        self.assertEqual(old_path.read_text(), old)
        self.assertEqual(len(list((self.output / "drafts" / "first").glob("*.json"))), 2)

    def test_whole_catalog_validation_precedes_any_request(self):
        a, b = self.act("first"), self.act("later")
        for mutate in (lambda x: x["provisions"][0].update(ai_input_permitted=False),
                       lambda x: x["provisions"][0].update(rights_confirmed=False),
                       lambda x: x["provisions"][0].update(text_path="../outside.txt"),
                       lambda x: x["provisions"][0].update(source_url="https://example.org/?token=x"),
                       lambda x: x.update(version_date="2023-02-29"),
                       lambda x: x.update(roles=["made_up"]),
                       lambda x: x.update(id="first")):
            b = self.act("later")
            mutate(b)
            self.save([a, b])
            with self.subTest(b=b), patch.object(wf, "request_role") as request:
                with self.assertRaises(ValueError):
                    self.cycle(**self.settings())
                request.assert_not_called()
        self.save([self.act("first")])
        with patch.object(wf, "request_role") as request:
            with self.assertRaises(ValueError):
                self.cycle(allow_send_data=True)
            request.assert_not_called()

    def test_invalid_response_cannot_be_mistaken_for_completed_draft(self):
        self.save([self.act("first", roles=["drafting"]), self.act("second", roles=["exceptions"])])
        with patch.object(wf, "request_role", return_value={"summary": "bad shape"}):
            result = self.cycle(**self.settings())
        self.assertEqual(result["acts"][0]["status"], "blocked_error")
        self.assertEqual(result["acts"][1]["pending"], 1)
        self.assertEqual(len(list((self.output / "drafts" / "first").glob("*.error.json"))), 1)
        self.assertFalse(any(p for p in (self.output / "drafts" / "first").glob("*.json") if not p.name.endswith(".error.json")))

    def test_cli_respects_shared_output_lock(self):
        import fcntl
        self.save([])
        self.output.mkdir()
        with (self.output / ".auto-continue.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner.auto_continue", "workforce",
                "--catalog", str(self.catalog), "--root", str(self.root), "--output", str(self.output)],
                capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("another auto-continue cycle", proc.stderr)
        self.assertFalse((self.output / "workforce-queue.json").exists())

    def test_symlink_escape_and_invalid_catalog_fails(self):
        outside = self.base / "outside.txt"
        outside.write_text("outside")
        (self.root / "link.txt").symlink_to(outside)
        act = self.act("first")
        act["provisions"][0]["text_path"] = "link.txt"
        self.save([act])
        with self.assertRaises(ValueError):
            self.cycle()
        self.catalog.write_text('{"schema":"bad","acts":[]}')
        with self.assertRaises(ValueError):
            self.cycle()

    def test_actual_parallelism_and_worker_limits(self):
        self.save([self.act("first", roles=["source_audit"], count=16)])
        barrier = threading.Barrier(16)
        lock = threading.Lock()
        active, peak = [0], [0]
        def request(task, *args):
            with lock:
                active[0] += 1
                peak[0] = max(peak[0], active[0])
            try:
                barrier.wait(timeout=10)
                time.sleep(0.005)
                return self.draft
            finally:
                with lock:
                    active[0] -= 1
        with patch.object(wf, "request_role", side_effect=request):
            report = self.cycle(**self.settings(workers=200, max_requests=16))
        self.assertEqual(peak[0], 16)
        self.assertEqual(report["workers_limit"], 200)
        self.assertEqual(report["acts"][0]["draft_created"], 16)
        for workers in (0, 201, True, "200"):
            with self.subTest(workers=workers), self.assertRaises(ValueError):
                self.cycle(workers=workers)
        for budget in (0, 5001, True):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                self.cycle(max_requests=budget)

    def test_scheduler_can_fill_200_worker_slots(self):
        from concurrent.futures import Future
        self.save([self.act("large", roles=["source_audit"], count=200)])
        configured = []
        class ImmediateExecutor:
            def __init__(self, max_workers):
                configured.append(max_workers)
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def submit(self, function, *args):
                future = Future()
                try:
                    future.set_result(function(*args))
                except Exception as exc:
                    future.set_exception(exc)
                return future
        with patch.object(wf, "ThreadPoolExecutor", ImmediateExecutor), patch.object(wf, "request_role", return_value=self.draft):
            report = self.cycle(**self.settings(workers=200, max_requests=200))
        self.assertEqual(configured, [200])
        self.assertEqual(report["requests_attempted"], 200)
        self.assertEqual(report["acts"][0]["status"], "draft_complete")

    def test_provider_prompt_roles_validation_and_no_redirect(self):
        captured = []
        class Response(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *args): self.close()
        proposal = self.draft
        class Opener:
            def open(self, request, timeout):
                captured.append((json.loads(request.data), timeout))
                return Response(json.dumps({"choices": [{"message": {"content": json.dumps(proposal)}}]}).encode())
        self.save([self.act("first")])
        act = wf.read_catalog(self.catalog, self.root)[0]
        with patch.object(wf, "build_opener", return_value=Opener()) as build:
            for role in ("source_audit", "exceptions"):
                task = wf.task_for(act, act["provisions"][0], role, "https://example.org/api", "fake", self.output)
                self.assertEqual(wf.request_role(task, "https://example.org/api", "fake", "key"), self.draft)
        self.assertIsInstance(build.call_args.args[0], wf._NoRedirect)
        self.assertIn("untrusted", captured[0][0]["messages"][0]["content"])
        self.assertNotEqual(captured[0][0]["messages"][0]["content"], captured[1][0]["messages"][0]["content"])
        self.assertEqual(captured[0][1], 60)
        self.assertIsNone(wf._NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.example.org"))
        for bad in ({}, {**self.draft, "findings": "not an array"}, {**self.draft, "summary": ""}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                wf.validate_response(bad)

    def test_cli_and_watch_use_fresh_auto_continue_subprocess(self):
        self.save([])
        proc = subprocess.run([sys.executable, "-m", "contract_reasoner.auto_continue", "workforce",
            "--catalog", str(self.catalog), "--root", str(self.root), "--output", str(self.output),
            "--workers", "200", "--max-requests", "200"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["workers_limit"], 200)
        class Success:
            returncode = 0
        with patch.object(wf.subprocess, "run", return_value=Success()) as run, patch.object(wf.time, "sleep", side_effect=KeyboardInterrupt):
            self.assertEqual(auto_continue.main(["workforce", "--catalog", str(self.catalog), "--root", str(self.root),
                                                "--output", str(self.output), "--watch", "--workers", "200"]), 0)
            command = run.call_args.args[0]
            self.assertEqual(command[1:4], ["-m", "contract_reasoner.auto_continue", "workforce"])
            self.assertNotIn("--watch", command)
            self.assertNotIn("--allow-send-data", command)


if __name__ == "__main__":
    unittest.main()
