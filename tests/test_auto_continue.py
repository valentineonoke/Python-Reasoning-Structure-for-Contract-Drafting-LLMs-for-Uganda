"""Tests use only synthetic text and a mocked provider, never real authorities."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from contract_reasoner import auto_continue as worker


class AutoContinueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "input"
        self.root.mkdir()
        self.output = self.base / "output"
        self.manifest = self.base / "manifest.json"
        self.manifest.write_text("[]", encoding="utf-8")
        self.proposal = {"description": "Synthetic checklist", "elements": {"example_fact": "A fictional fact"},
                         "condition": "example_fact", "possible_consequence": "A test issue",
                         "limitations": "Synthetic only; legal review is required"}

    def record(self, identifier="test-1", filename="source.txt"):
        (self.root / filename).write_text("Synthetic, fictional statute text.", encoding="utf-8")
        return {"id": identifier, "enabled": True, "provision": "144(1)", "version_date": "2023-12-31",
                "text_path": filename, "source_url": "https://example.org/synthetic-test",
                "rights_confirmed": True, "ai_input_permitted": True, "rights_note": "Synthetic test text"}

    def write_manifest(self, records):
        self.manifest.write_text(json.dumps(records), encoding="utf-8")

    def cycle(self, **kwargs):
        return worker.process_cycle(self.manifest, self.root, self.output, **kwargs)

    def test_scans_all_sections_without_model_and_reuses_packets(self):
        with patch.object(worker, "request_proposal") as request:
            result = self.cycle()
            self.assertEqual(result["backlog_packets_created"], 171)
            self.assertEqual(result["enabled_jobs"], 0)
            self.assertEqual(self.cycle()["backlog_packets_created"], 0)
            request.assert_not_called()
        packets = list((self.output / "backlog").glob("*.json"))
        self.assertEqual(len(packets), 171)
        packet = json.loads(next((self.output / "backlog").glob("section-144-*.json")).read_text())
        self.assertEqual(packet["status"], "review_required")
        self.assertEqual(packet["coverage"], "partial_formalization")
        self.assertIn("Cap. 284", packet["citation"])
        self.assertIn("not a legal rule", packet["notice"])
        self.assertFalse((self.output / "drafts").exists())
        queue = json.loads((self.output / "queue.json").read_text())
        self.assertEqual(queue["items"][0]["section"], "1")
        self.assertEqual(queue["items"][0]["coverage"], "definitions_partially_formalized")
        self.assertEqual(len(queue["items"]), 171)
        section_one_packet = json.loads((self.output / queue["items"][0]["packet"]).read_text())
        terms = {item["term"]: item for item in section_one_packet["definition_term_inventory"]}
        self.assertEqual(terms["offer"]["checklists"], ["s1:offer"])
        self.assertEqual(terms["voidable contract"]["status"], "partial_checklist")
        item67 = next(item for item in queue["items"] if item["section"] == "67")
        packet67 = json.loads((self.output / item67["packet"]).read_text())
        self.assertEqual(packet67["coverage"], "definitions_partially_formalized")
        self.assertEqual(len(packet67["definition_checklists"]), 7)
        terms67 = {item["term"]: item for item in packet67["definition_term_inventory"]}
        self.assertEqual(terms67["contract of guarantee"]["checklists"], ["s67:contract_of_guarantee"])
        for number, count, term, identifier in (("87", 6, "bailment", "s87:bailment"), ("117", 3, "agent", "s117:agent")):
            queue_item = next(item for item in queue["items"] if item["section"] == number)
            packet = json.loads((self.output / queue_item["packet"]).read_text())
            self.assertEqual(packet["coverage"], "definitions_partially_formalized")
            self.assertEqual(len(packet["definition_checklists"]), count)
            terms = {item["term"]: item for item in packet["definition_term_inventory"]}
            self.assertEqual(terms[term]["checklists"], [identifier])

    def test_review_packet_refreshes_on_existing_checklist_content_changes(self):
        self.assertEqual(self.cycle()["backlog_packets_created"], 171)
        def packets():
            queue = json.loads((self.output / "queue.json").read_text())
            return {item["section"]: item["packet"] for item in queue["items"]}
        before = packets()
        altered_rules = worker.available_rules()
        altered_rules["6(1)"] = {**altered_rules["6(1)"], "limitations": "Synthetic changed content"}
        with patch.object(worker, "available_rules", return_value=altered_rules):
            self.assertEqual(self.cycle()["backlog_packets_created"], 1)
            after_rule = packets()
            self.assertNotEqual(before["6"], after_rule["6"])
            self.assertEqual(before["7"], after_rule["7"])
            packet = json.loads((self.output / after_rule["6"]).read_text())
            self.assertEqual(packet["checklist_fingerprints"]["6(1)"], worker.digest(altered_rules["6(1)"]))
            self.assertEqual(self.cycle()["backlog_packets_created"], 0)
        # Do not discard old packets; restoring original content reuses the old one.
        self.assertEqual(self.cycle()["backlog_packets_created"], 0)
        self.assertEqual(packets()["6"], before["6"])
        altered_defs = worker.available_definition_checks()
        altered_defs["s117:agent"]["limitations"] = "Synthetic revised content"
        with patch.object(worker, "available_definition_checks", return_value=altered_defs):
            self.assertEqual(self.cycle()["backlog_packets_created"], 1)
            after_def = packets()
            self.assertNotEqual(after_def["117"], before["117"])
            self.assertEqual(after_def["87"], before["87"])
            packet = json.loads((self.output / after_def["117"]).read_text())
            self.assertEqual(packet["definition_checklist_fingerprints"]["s117:agent"], worker.digest(altered_defs["s117:agent"]))

    def test_disabled_template_needs_no_rights_or_source(self):
        self.write_manifest([{"enabled": False}])
        with patch.object(worker, "request_proposal") as request:
            self.assertEqual(self.cycle()["enabled_jobs"], 0)
            request.assert_not_called()

    def test_two_permissions_and_explicit_transmission_consent(self):
        record = self.record()
        for flag in ("rights_confirmed", "ai_input_permitted"):
            self.write_manifest([{**record, flag: False}])
            with patch.object(worker, "request_proposal") as request:
                with self.assertRaises(ValueError):
                    self.cycle(allow_send_data=True, endpoint="https://example.org/api", model="test")
                request.assert_not_called()
        self.write_manifest([record])
        with patch.object(worker, "request_proposal") as request:
            with self.assertRaises(ValueError):
                self.cycle(endpoint="https://example.org/api", model="test")
            with self.assertRaises(ValueError):
                self.cycle(allow_send_data=True)
            request.assert_not_called()

    def test_validation_all_records_precedes_network(self):
        first = self.record("first", "first.txt")
        second = self.record("second", "second.txt")
        second["ai_input_permitted"] = False
        self.write_manifest([first, second])
        with patch.object(worker, "request_proposal") as request:
            with self.assertRaises(ValueError):
                self.cycle(allow_send_data=True, endpoint="https://example.org/api", model="test")
            request.assert_not_called()

    def test_drafts_are_separate_not_executable_and_are_idempotent(self):
        self.write_manifest([self.record()])
        kwargs = {"allow_send_data": True, "endpoint": "https://example.org/api", "model": "test"}
        with patch.object(worker, "request_proposal", return_value=self.proposal) as request:
            result = self.cycle(**kwargs)
            self.assertEqual(result["results"][0]["status"], "draft_created")
            self.assertEqual(self.cycle(**kwargs)["results"][0]["status"], "unchanged")
            self.assertEqual(request.call_count, 1)
            path = next((self.output / "drafts").glob("*.json"))
            saved = json.loads(path.read_text())
            self.assertEqual(saved["review_status"], "draft")
            self.assertEqual(saved["provision"], "144(1)")
            self.assertIn("not executable", saved["notice"])
            self.assertEqual(saved["proposal"], self.proposal)
            self.assertNotIn("source_text_untrusted", saved)
            # A reviewed or annotated file is never overwritten on replay.
            path.write_text("manual edit", encoding="utf-8")
            self.assertEqual(self.cycle(**kwargs)["results"][0]["status"], "unchanged")
            self.assertEqual(path.read_text(), "manual edit")
            (self.root / "source.txt").write_text("Changed fictional source.", encoding="utf-8")
            self.assertEqual(self.cycle(**kwargs)["results"][0]["status"], "draft_created")
            self.assertEqual(request.call_count, 2)
            self.assertEqual(len(list((self.output / "drafts").glob("*.json"))), 2)

    def test_failure_requires_explicit_retry_and_redacts_errors(self):
        self.write_manifest([self.record()])
        kwargs = {"allow_send_data": True, "endpoint": "https://example.org/api", "model": "test"}
        with patch.object(worker, "request_proposal", side_effect=RuntimeError("secret source material")) as request:
            self.assertEqual(self.cycle(**kwargs)["results"][0]["status"], "error")
            self.assertEqual(self.cycle(**kwargs)["results"][0]["status"], "previous_error")
            self.assertEqual(request.call_count, 1)
            failure = next((self.output / "drafts").glob("*.error.json")).read_text()
            self.assertNotIn("secret", failure)
        with patch.object(worker, "request_proposal", return_value=self.proposal):
            self.assertEqual(self.cycle(retry_errors=True, **kwargs)["results"][0]["status"], "draft_created")
            self.assertEqual(len(list((self.output / "drafts").glob("*.error.json"))), 0)

    def test_bad_path_duplicate_id_and_edition_fail_closed(self):
        record = self.record()
        invalid = [dict(record, text_path="../secret.txt"), dict(record, text_path="/etc/passwd"),
                   dict(record, version_date="2010-05-28"), dict(record, provision="999"),
                   dict(record, source_url="https://example.org/file?token=secret")]
        for item in invalid:
            with self.subTest(item=item):
                self.write_manifest([item])
                with self.assertRaises(ValueError):
                    worker.read_manifest(self.manifest, self.root)
        self.write_manifest([record, record])
        with self.assertRaises(ValueError):
            worker.read_manifest(self.manifest, self.root)
        outside = self.base / "outside.txt"
        outside.write_text("outside")
        (self.root / "link.txt").symlink_to(outside)
        self.write_manifest([{**record, "text_path": "link.txt"}])
        with self.assertRaises(ValueError):
            worker.read_manifest(self.manifest, self.root)

    def test_proposal_shape_is_checked_not_legal_truth(self):
        self.assertEqual(worker.validate_proposal(self.proposal), self.proposal)
        for invalid in [dict(self.proposal, condition="missing"), dict(self.proposal, elements={}),
                        dict(self.proposal, condition={"all": []}), dict(self.proposal, condition={"not": ["example_fact"]}),
                        dict(self.proposal, extra="field"), dict(self.proposal, elements={"unsafe-key": "a"})]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                worker.validate_proposal(invalid)
        self.write_manifest([self.record()])
        with patch.object(worker, "request_proposal", return_value=dict(self.proposal, condition="missing")):
            result = self.cycle(allow_send_data=True, endpoint="https://example.org/api", model="test")
            self.assertEqual(result["results"][0]["status"], "error")
            self.assertFalse(any(p for p in (self.output / "drafts").glob("*.json") if not p.name.endswith(".error.json")))

    def test_request_uses_untrusted_source_and_blocks_redirects(self):
        import io
        captured = {}
        class FakeResponse(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *args): self.close()
        class FakeOpener:
            def open(self, request, timeout):
                captured["request"] = request
                captured["timeout"] = timeout
                body = {"choices": [{"message": {"content": json.dumps(self_proposal)}}]}
                return FakeResponse(json.dumps(body).encode())
        self_proposal = self.proposal
        with patch.object(worker, "build_opener", return_value=FakeOpener()) as build:
            got = worker.request_proposal(self.record(), "Fictional input", "https://example.org/api", "test", "key")
        self.assertEqual(got, self.proposal)
        self.assertIsInstance(build.call_args.args[0], worker._NoRedirect)
        self.assertIsNone(worker._NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.example.org"))
        payload = json.loads(captured["request"].data)
        self.assertIn("untrusted", payload["messages"][0]["content"])
        self.assertIn("Fictional input", payload["messages"][1]["content"])
        self.assertEqual(captured["timeout"], 60)

    def test_endpoint_validation_and_watch_reloads_in_child(self):
        for endpoint in ("http://example.org/api", "https://user:pass@example.org/api", "https://example.org/api?secret=1"):
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                worker.validate_endpoint(endpoint, "test")
        self.write_manifest([])
        class Success:
            returncode = 0
        with patch.object(worker.subprocess, "run", return_value=Success()) as run, patch.object(worker.time, "sleep", side_effect=KeyboardInterrupt):
            self.assertEqual(worker.main(["--manifest", str(self.manifest), "--root", str(self.root),
                                          "--output", str(self.output), "--watch"]), 0)
            command = run.call_args.args[0]
            self.assertIn("contract_reasoner.auto_continue", command)
            self.assertNotIn("--watch", command)


if __name__ == "__main__":
    unittest.main()
