import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from contract_reasoner.cases import import_cases, load_cases, retrieve, validate_case, cases_for_section
from contract_reasoner.coverage import section_index
from contract_reasoner.llm import generate
from contract_reasoner.reasoning import analyze


def sample_case(case_id="fiction-1", facts="payment for timber", holding="agreement and consent"):
    # Synthetic fixture, not an actual judicial decision.
    return {"id": case_id, "title": "Fictional case", "citation": "TEST ONLY",
            "court": "Test court", "decision_date": "2020-01-01",
            "source_url": "https://example.org/test", "statute_version_date": "2010-05-28",
            "sections": ["10(1)"], "facts": facts, "holding": holding,
            "treatment": "Fictional fixture only", "review_status": "approved", "reviewer": "test"}


class ReasoningTests(unittest.TestCase):
    def test_unknowns_do_not_become_false(self):
        result = analyze({"agreement": True, "free_consent": None})
        self.assertEqual(result["checks"][0]["status"], "asserted")
        self.assertEqual(result["checks"][1]["status"], "unknown")
        self.assertIn("Insufficient", result["summary"])

    def test_true_is_not_a_legal_determination(self):
        keys = [check["key"] for check in analyze({})["checks"]]
        self.assertIn("not a validity determination", analyze(dict.fromkeys(keys, True))["summary"])

    def test_distinct_legal_versions(self):
        self.assertEqual(analyze({}, "2023-12-31")["rule"]["section"], "9(1)")
        self.assertEqual(analyze({}, "2010-05-28")["rule"]["section"], "10(1)")
        self.assertEqual(analyze({}, "2023-12-31")["definitions"]["agreement"]["section"], "1")
        with self.assertRaises(ValueError):
            analyze({}, "2024-01-01")

    def test_coverage_inventory_not_formalized_rules(self):
        index = section_index()
        self.assertEqual([entry["section"] for entry in index[:-1]], [str(n) for n in range(1, 171)])
        self.assertEqual(index[-1]["section"], "Schedule")
        self.assertEqual(index[8]["formalized_subsections"], ["9(1)"])
        self.assertTrue(all(entry["coverage"] == "indexed_only" for entry in index if entry["section"] not in ("9", "17", "22")))

    def test_additional_issue_spotting_rules(self):
        result = analyze({"meaning_not_certain": True, "meaning_not_capable_of_being_made_certain": None}, section="22")
        self.assertIn("Insufficient", result["summary"])
        self.assertEqual(result["rule"]["section"], "22")
        result = analyze({"contract_entered_due_to_mistake_about_ugandan_law": True}, section="17")
        self.assertIn("not independently verified", result["summary"])
        with self.assertRaises(ValueError):
            analyze({}, section="170")
        with self.assertRaises(ValueError):
            analyze({}, "2010-05-28", "17")

    def test_false_and_invalid_inputs(self):
        self.assertIn("disputed", analyze({"capacity": False})["summary"])
        for bad in ({"capacity": 1}, {"capacity": "false"}, {"typo": True}, []):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                analyze(bad)


class CorpusTests(unittest.TestCase):
    def test_validation(self):
        for field, value in [("review_status", "draft"), ("source_url", "not a url"),
                             ("decision_date", "bad"), ("sections", ["11"]), ("reviewer", "")]:
            case = sample_case()
            case[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_case(case)

    def test_import_atomic_and_duplicate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.json"
            self.assertEqual(import_cases(path, [sample_case()]), 1)
            before = path.read_text()
            with self.assertRaises(ValueError):
                import_cases(path, [sample_case("new"), sample_case()])
            self.assertEqual(path.read_text(), before)
            self.assertEqual(len(load_cases(path)), 1)

    def test_revised_links_and_version_separation(self):
        old = sample_case("old")
        revised = dict(sample_case("new"), statute_version_date="2023-12-31", sections=["9(1)"])
        other = dict(sample_case("other"), statute_version_date="2023-12-31", sections=["10"])
        for case in (old, revised, other):
            validate_case(case)
        self.assertEqual([c["id"] for c in cases_for_section([old, revised, other], "2023-12-31", "9(1)")], ["new"])
        self.assertEqual([c["id"] for c in cases_for_section([old, revised, other], "2010-05-28", "10(1)")], ["old"])
        with self.assertRaises(ValueError):
            validate_case(dict(revised, sections=["171"]))
        with self.assertRaises(ValueError):
            validate_case(dict(old, sections=["9(1)"]))

    def test_retrieval_learns_from_reviewed_corpus(self):
        a, b = sample_case("a"), sample_case("b", facts="rental of vehicles", holding="capacity")
        self.assertEqual(retrieve("timber", [a, b])[0]["case"]["id"], "a")
        self.assertEqual(retrieve("vehicles", [a, b])[0]["case"]["id"], "b")
        self.assertEqual(retrieve("nonmatchingword", [a, b]), [])
        self.assertEqual(retrieve("", [a, b]), [])
        with self.assertRaises(ValueError):
            retrieve("x", [dict(a, review_status="draft")])


class CLITests(unittest.TestCase):
    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / "facts.json").write_text('{"agreement": true}', encoding="utf-8")
            (base / "input.json").write_text(json.dumps([sample_case()]), encoding="utf-8")
            def run(*args):
                return subprocess.run([sys.executable, "-m", "contract_reasoner", *args], text=True, capture_output=True)
            imported = run("import-cases", "--input", str(base / "input.json"), "--cases", str(base / "cases.json"))
            self.assertEqual(imported.returncode, 0, imported.stderr)
            result = run("analyze", "--version", "2010-05-28", "--facts", str(base / "facts.json"), "--cases", str(base / "cases.json"), "--query", "timber")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["case_search"]["results"][0]["case"]["id"], "fiction-1")
            denied = run("analyze", "--facts", str(base / "facts.json"), "--llm-endpoint", "https://example.org", "--llm-model", "test")
            self.assertEqual(denied.returncode, 2)
            self.assertIn("--allow-send-data", denied.stderr)
            missing = run("analyze", "--facts", str(base / "facts.json"), "--cases", str(base / "missing.json"))
            self.assertEqual(missing.returncode, 2)

    def test_llm_adapter_mock(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return b'{"choices": [{"message": {"content": "unverified narrative"}}]}'
        with patch("contract_reasoner.llm.urlopen", return_value=Response()) as call:
            self.assertEqual(generate({"facts": "test"}, "https://example.org/v1/chat/completions", "test-model", "test-key"), "unverified narrative")
            request = call.call_args.args[0]
            self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        with self.assertRaises(ValueError):
            generate({}, "http://example.org", "test")


if __name__ == "__main__":
    unittest.main()
