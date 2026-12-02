"""Non-authoritative regressions for distinct statutory remedies issues."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


INDICATOR = {True: "asserted_match", False: "not_matched", None: "unknown"}


def conjunction(a, b):
    return False if a is False or b is False else None if a is None or b is None else True


def disjunction(a, b):
    return True if a is True or b is True else None if a is None or b is None else False


class RemediesSourceAuditTests(unittest.TestCase):
    def test_paid_and_payable_branches_have_different_effects(self):
        discharge_key = "parties_discharged_under_65_1"
        paid_key = "sum_paid_under_contract_before_discharge"
        payable_key = "sum_payable_under_contract_before_discharge"
        for discharge, paid, payable in itertools.product((True, False, None), repeat=3):
            facts = {discharge_key: discharge, paid_key: paid, payable_key: payable}
            with self.subTest(facts=facts):
                report = analyze(facts, section="65(2)")
                branches = {branch["id"]: branch for branch in report["branch_indicators"]}
                self.assertEqual(report["condition_indicator"], INDICATOR[conjunction(discharge, disjunction(paid, payable))])
                self.assertEqual(branches["sum_paid"]["indicator"], INDICATOR[conjunction(discharge, paid)])
                self.assertEqual(branches["sum_payable"]["indicator"], INDICATOR[conjunction(discharge, payable)])
                self.assertIn("not determined", report["summary"])
                self.assertIn("not verified facts", report["branch_notice"])
        self.assertIn("recovery", branches["sum_paid"]["source_effect_if_applicable"])
        self.assertIn("ceasing to be payable", branches["sum_payable"]["source_effect_if_applicable"])
        self.assertIn("may be distinct", report["rule"]["limitations"])
        self.assertIn("65(3)–(7)", report["rule"]["limitations"])
        with self.assertRaisesRegex(ValueError, "unknown fact keys"):
            analyze({"sum_paid_or_payable_before_discharge": True}, section="65(2)")

    def test_fundamental_and_nonfundamental_branches_are_independent(self):
        keys = ("claimant_committed_fundamental_breach", "claimant_committed_nonfundamental_breach")
        for fundamental, nonfundamental in itertools.product((True, False, None), repeat=2):
            with self.subTest(fundamental=fundamental, nonfundamental=nonfundamental):
                report = analyze(dict(zip(keys, (fundamental, nonfundamental))), section="63(2)(f)")
                branches = {branch["id"]: branch for branch in report["branch_indicators"]}
                self.assertEqual(branches["fundamental_breach"]["indicator"], INDICATOR[fundamental])
                self.assertEqual(branches["nonfundamental_breach"]["indicator"], INDICATOR[nonfundamental])
                self.assertEqual(report["condition_indicator"], INDICATOR[disjunction(fundamental, nonfundamental)])
                self.assertIn("not determined", report["summary"])
        self.assertIn("non-entitlement", branches["fundamental_breach"]["source_effect_if_applicable"])
        self.assertIn("subject to the claimant paying compensation", branches["nonfundamental_breach"]["source_effect_if_applicable"])
        self.assertIn("distinct breaches", report["rule"]["limitations"])

    def test_joined_benefit_wording_and_no_automatic_cross_reference(self):
        self.assertIn("construction", available_rules()["65(4)"]["limitations"])
        report = analyze({"parties_discharged_under_65_1": True}, section="65(2)")
        self.assertEqual(report["condition_indicator"], "unknown")
        self.assertTrue(all(b["indicator"] == "unknown" for b in report["branch_indicators"]))
        report = analyze({}, section="65(3)")
        self.assertEqual(report["condition_indicator"], "unknown")
        self.assertIn("Judicial discretion", report["rule"]["limitations"])

    def test_cli_keeps_payable_issue_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"parties_discharged_under_65_1": True,
                                        "sum_paid_under_contract_before_discharge": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "65(2)", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["condition_indicator"], "asserted_match")
            self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]},
                             {"sum_paid": "asserted_match", "sum_payable": "unknown"})


if __name__ == "__main__":
    unittest.main()
