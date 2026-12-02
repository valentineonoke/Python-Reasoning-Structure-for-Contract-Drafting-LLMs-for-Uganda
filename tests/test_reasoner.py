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
from contract_reasoner.reasoning import analyze, available_rules, evaluate_condition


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
        result = analyze(dict.fromkeys(keys, True))
        self.assertEqual(result["condition_indicator"], "asserted_match")
        self.assertIn("legal consequence is not determined", result["summary"])

    def test_definition_scope(self):
        from contract_reasoner.statute import DEFINITIONS_2023
        expected = {"acceptance", "agreement", "coercion", "consent", "consideration", "consideration for a promise", "contingent contract", "contract", "currency point", "documents of title to goods", "mercantile agent", "Minister", "misrepresentation", "offer", "promise", "promisee", "promisor", "reciprocal promises", "void agreement", "voidable contract"}
        self.assertEqual(set(DEFINITIONS_2023), expected)
        self.assertTrue(all(item["section"] == "1" and item["review_status"] == "unreviewed_paraphrase" for item in DEFINITIONS_2023.values()))
        self.assertEqual(set(section_index()[0]["definition_terms"]), expected)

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
        self.assertEqual(set(index[8]["formalized_subsections"]), {"9(1)", "9(2)", "9(3)", "9(4)", "9(5)", "9(6)", "9(7)"})
        self.assertEqual(index[-1]["coverage"], "value_paraphrased_only")
        for section in map(str, range(2, 9)):
            self.assertEqual(index[int(section)-1]["coverage"], "partial_formalization")

    def test_additional_issue_spotting_rules(self):
        result = analyze({"meaning_not_certain": True, "meaning_not_capable_of_being_made_certain": None}, section="22")
        self.assertIn("Insufficient", result["summary"])
        self.assertEqual(result["rule"]["section"], "22")
        result = analyze({"contract_entered_due_to_mistake_about_ugandan_law": True}, section="17")
        self.assertEqual(result["condition_indicator"], "asserted_match")
        self.assertIn("legal consequence is not determined", result["summary"])
        self.assertEqual(analyze({}, section="170")["condition_indicator"], "unknown")
        with self.assertRaises(ValueError):
            analyze({}, "2010-05-28", "17")

    def test_false_and_invalid_inputs(self):
        result = analyze({"capacity": False})
        self.assertEqual(result["condition_indicator"], "not_matched")
        self.assertEqual(next(item for item in result["checks"] if item["key"] == "capacity")["status"], "disputed_or_absent")
        for bad in ({"capacity": 1}, {"capacity": "false"}, {"typo": True}, []):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                analyze(bad)


class CommunicationTests(unittest.TestCase):
    def test_three_valued_logic(self):
        for a, b, and_result, or_result in [
            (True, True, True, True), (True, False, False, True),
            (True, None, None, True), (False, False, False, False),
            (False, None, False, None), (None, None, None, None),
        ]:
            with self.subTest(a=a, b=b):
                facts = {"a": a, "b": b}
                self.assertIs(evaluate_condition({"all": ["a", "b"]}, facts), and_result)
                self.assertIs(evaluate_condition({"any": ["a", "b"]}, facts), or_result)

    def test_every_communication_condition_references_declared_fields(self):
        def leaves(expr):
            if isinstance(expr, str):
                return {expr}
            return set().union(*(leaves(item) for item in next(iter(expr.values()))))
        rules = available_rules()
        for name, rule in rules.items():
            if "condition" not in rule:
                continue
            with self.subTest(name=name):
                condition_leaves = leaves(rule["condition"])
                branch_leaves = set().union(*(leaves(branch["condition"]) for branch in rule.get("branches", [])))
                self.assertTrue(condition_leaves.issubset(rule["elements"]))
                self.assertEqual(condition_leaves | branch_leaves, set(rule["elements"]))
                self.assertEqual(analyze({}, section=name)["condition_indicator"], "unknown")
                # Every fact must be a bool or null, never an inferred finding.
                key = next(iter(rule["elements"]))
                with self.assertRaises(ValueError):
                    analyze({key: 1}, section=name)

    def test_offer_communication_alternatives(self):
        base = {"offeror_act_or_omission": True, "intended_to_communicate_offer": False}
        self.assertEqual(analyze(base, section="2(1)")["condition_indicator"], "unknown")
        self.assertEqual(analyze({**base, "effect_of_communicating_offer": True}, section="2(1)")["condition_indicator"], "asserted_match")
        self.assertEqual(analyze({**base, "effect_of_communicating_offer": False}, section="2(1)")["condition_indicator"], "not_matched")

    def test_timing_and_party_specific_acceptance(self):
        facts = {"acceptance_in_transmission_to_offeror": True, "acceptance_outside_acceptor_power": None}
        self.assertEqual(analyze(facts, section="3(2)(a)")["condition_indicator"], "unknown")
        facts["acceptance_outside_acceptor_power"] = True
        self.assertEqual(analyze(facts, section="3(2)(a)")["condition_indicator"], "asserted_match")
        with self.assertRaises(ValueError):
            analyze(facts, section="3(2)(b)")

    def test_lapse_and_prescribed_manner(self):
        result = analyze({"no_time_prescribed": True, "reasonable_time_lapsed": True, "no_acceptance_communicated": True}, section="5(b)")
        self.assertEqual(result["condition_indicator"], "asserted_match")
        with self.assertRaises(ValueError):
            analyze({"no_time_prescribed": True, "prescribed_time_lapsed": True}, section="5(b)")
        with self.assertRaises(ValueError):
            analyze({"no_manner_prescribed": True, "manner_prescribed": True}, section="6(1)")
        result = analyze({"manner_prescribed": True, "acceptance_not_in_prescribed_manner": True,
                          "within_reasonable_time_after_communication": True}, section="6(2)")
        self.assertEqual(result["condition_indicator"], "asserted_match")
        self.assertIn("may demand", result["rule"]["possible_consequence"])

    def test_section_ten_age_exception_is_not_automatic_capacity(self):
        facts = {"person_at_least_16": True}
        self.assertEqual(analyze(facts, section="10(2)")["condition_indicator"], "unknown")
        self.assertIn("not a blanket rule", analyze(facts, section="10(2)")["rule"]["limitations"])
        general = {"person_at_least_18": False, "person_of_sound_mind": True, "not_disqualified_by_applicable_law": True}
        self.assertEqual(analyze(general, section="10(1)")["condition_indicator"], "not_matched")
        self.assertIn("not determined", analyze(general, section="10(1)")["summary"])

    def test_section_nine_writing_not_a_validity_finding(self):
        result = analyze({"contract_of_guarantee": True, "contract_of_indemnity": None}, section="9(6)")
        self.assertEqual(result["condition_indicator"], "asserted_match")
        self.assertIn("not determined", result["summary"])
        result = analyze({"subject_matter_exceeds_25_currency_points": None}, section="9(5)")
        self.assertEqual(result["condition_indicator"], "unknown")
        result = analyze({"in_form_of_data_message": True, "accessible_for_subsequent_reference": True,
                          "otherwise_in_words": False}, section="9(3)")
        self.assertEqual(result["condition_indicator"], "not_matched")
        self.assertIn("other forms of writing", result["rule"]["limitations"])

    def test_communication_cases_allow_nested_subsection_ids(self):
        case = dict(sample_case("nested"), statute_version_date="2023-12-31", sections=["3(2)(a)"])
        self.assertEqual(validate_case(case)["sections"], ["3(2)(a)"])
        self.assertEqual(len(cases_for_section([case], "2023-12-31", "3(2)(a)")), 1)
        self.assertEqual(cases_for_section([case], "2023-12-31", "3(2)"), [])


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

    def test_discovery_and_new_cli_checklist(self):
        def run(*args):
            return subprocess.run([sys.executable, "-m", "contract_reasoner", *args], text=True, capture_output=True)
        discovered = run("rules", "--rule", "2(1)")
        self.assertEqual(discovered.returncode, 0, discovered.stderr)
        self.assertIn("offeror_act_or_omission", json.loads(discovered.stdout)["rules"]["2(1)"]["elements"])
        definitions = run("definitions", "--term", "acceptance")
        self.assertEqual(definitions.returncode, 0, definitions.stderr)
        self.assertEqual(json.loads(definitions.stdout)["definitions"]["acceptance"]["section"], "1")
        example = run("analyze", "--rule", "2(1)", "--facts", "examples/offer-communication-facts.json")
        self.assertEqual(example.returncode, 0, example.stderr)
        self.assertEqual(json.loads(example.stdout)["condition_indicator"], "asserted_match")
        missing = run("rules", "--rule", "3(2)")
        self.assertEqual(missing.returncode, 2)

    def test_llm_rights_guard_blocks_network(self):
        import contextlib
        import io
        from contract_reasoner.__main__ import main
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            facts = base / "facts.json"
            facts.write_text('{"agreement": true}')
            args = ["analyze", "--facts", str(facts), "--llm-endpoint", "https://example.org/v1/chat/completions",
                    "--llm-model", "test", "--allow-send-data"]
            with patch("contract_reasoner.__main__.generate") as mocked, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 2)
                mocked.assert_not_called()
            case = dict(sample_case(), ai_input_permission=False)
            cases = base / "cases.json"
            cases.write_text(json.dumps([case]))
            args.extend(["--confirm-rights-for-llm", "--version", "2010-05-28", "--cases", str(cases), "--query", "timber"])
            with patch("contract_reasoner.__main__.generate") as mocked, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 2)
                mocked.assert_not_called()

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
