"""Unreviewed source-audit regressions for contract performance issues."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


STATUS = {True: "asserted_match", False: "not_matched", None: "unknown"}


def all_values(*values):
    return False if False in values else None if None in values else True


class PerformanceEffectsAuditTests(unittest.TestCase):
    def test_unaccepted_offer_and_section_33_2_qualification_are_distinct(self):
        keys = ("promisor_offered_performance_to_promisee", "offer_not_accepted", "offer_satisfies_conditions_under_33_2")
        for values in itertools.product((True, False, None), repeat=3):
            facts = dict(zip(keys, values))
            with self.subTest(facts=facts):
                report = analyze(facts, section="33(1)")
                branches = {b["id"]: b for b in report["branch_indicators"]}
                self.assertEqual(report["condition_indicator"], STATUS[all_values(*values[:2])])
                self.assertEqual(branches["nonperformance_responsibility"]["indicator"], STATUS[all_values(*values)])
                self.assertEqual(branches["preservation_of_rights"]["indicator"], STATUS[all_values(*values)])
                self.assertIn("not determined", report["summary"])
                self.assertIn("not verified facts", report["branch_notice"])
        self.assertIn("not responsible", branches["nonperformance_responsibility"]["source_effect_if_applicable"])
        self.assertIn("does not lose rights", branches["preservation_of_rights"]["source_effect_if_applicable"])
        self.assertIn("effect of an unmet condition require review", report["rule"]["limitations"])

    def test_section_33_checks_do_not_infer_qualification_across_rules(self):
        all_elements = dict.fromkeys(available_rules()["33(2)"]["elements"], True)
        self.assertEqual(analyze(all_elements, section="33(2)")["condition_indicator"], "asserted_match")
        report = analyze({"promisor_offered_performance_to_promisee": True, "offer_not_accepted": True}, section="33(1)")
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertTrue(all(b["indicator"] == "unknown" for b in report["branch_indicators"]))
        self.assertIn("not inferred", report["rule"]["limitations"])

    def test_section_35_uses_source_intention_without_personal_performance_conclusion(self):
        key = "case_shows_intention_promise_to_be_performed_by_promisor"
        for section in ("35", "35(a)"):
            with self.subTest(section=section):
                self.assertEqual(analyze({key: True}, section=section)["condition_indicator"], "asserted_match")
                self.assertEqual(analyze({key: False}, section=section)["condition_indicator"], "not_matched")
        with self.assertRaisesRegex(ValueError, "unknown fact keys"):
            analyze({"parties_intended_promisor_personally_perform": True}, section="35")
        self.assertIn("Whether the intention requires personal performance", available_rules()["35"]["limitations"])
        self.assertIn("relationship", available_rules()["35(b)"]["limitations"])

    def test_effects_and_wording_qualifications_are_precise(self):
        models = available_rules()
        self.assertIn("shall not afterwards enforce", models["36"]["possible_consequence"])
        self.assertIn("nothing in section 38", models["38(2)"]["possible_consequence"])
        self.assertIn("other law", models["38(2)"]["limitations"])
        self.assertIn("manner and at a time", models["41(5)"]["possible_consequence"])
        self.assertIn("does not settle", models["41(5)"]["limitations"])

    def test_cli_reports_unknown_offer_conditions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"promisor_offered_performance_to_promisee": True, "offer_not_accepted": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "33(1)", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["condition_indicator"], "asserted_match")
            self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]},
                             {"nonperformance_responsibility": "unknown", "preservation_of_rights": "unknown"})


if __name__ == "__main__":
    unittest.main()
