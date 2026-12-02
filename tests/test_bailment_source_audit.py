"""Source-audit regressions; no checklist establishes a legal outcome."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


class BailmentSourceAuditTests(unittest.TestCase):
    def test_mixture_issue_independent_of_incurred_expense_or_damage(self):
        for mixture, expense, damage in itertools.product((True, False, None), repeat=3):
            facts = {"mixture_under_95_2": mixture,
                     "separation_or_division_expenses": expense,
                     "damage_arose_from_mixture": damage}
            with self.subTest(facts=facts):
                report = analyze(facts, section="95(3)")
                indicator = {True: "asserted_match", False: "not_matched", None: "unknown"}
                self.assertEqual(report["condition_indicator"], indicator[mixture])
                branches = {branch["id"]: branch["indicator"] for branch in report["branch_indicators"]}
                def and_value(a, b):
                    return False if a is False or b is False else None if a is None or b is None else True
                self.assertEqual(branches["incurred_separation_expenses"], indicator[and_value(mixture, expense)])
                self.assertEqual(branches["damage"], indicator[and_value(mixture, damage)])
                self.assertIn("not determined", report["summary"])
                self.assertIn("not verified facts", report["branch_notice"])
        report = analyze({"mixture_under_95_2": True}, section="95(3)")
        self.assertIn("prospective obligation", report["rule"]["limitations"])

    def test_damage_branch_requires_interpretive_assertion_but_deprivation_does_not(self):
        no_deprivation = {"third_person_wrongfully_deprived_bailee_of_use": False,
                          "third_person_wrongfully_deprived_bailee_of_possession": False}
        damage = {**no_deprivation, "third_person_damaged_bailed_goods": True}
        self.assertEqual(analyze(damage, section="116(1)")["condition_indicator"], "unknown")
        self.assertEqual(analyze({**damage, "statutory_damage_branch_applies": False}, section="116(1)")["condition_indicator"], "not_matched")
        self.assertEqual(analyze({**damage, "statutory_damage_branch_applies": True}, section="116(1)")["condition_indicator"], "asserted_match")
        self.assertEqual(analyze({"third_person_wrongfully_deprived_bailee_of_use": True}, section="116(1)")["condition_indicator"], "asserted_match")
        self.assertEqual(analyze({"third_person_wrongfully_deprived_bailee_of_possession": True}, section="116(1)")["condition_indicator"], "asserted_match")
        self.assertIn("Whether the word 'wrongfully' also qualifies", available_rules()["116(1)"]["limitations"])
        self.assertIn("not determined", analyze(damage, section="116(1)")["summary"])

    def test_joined_wording_and_transcription_are_flagged(self):
        models = available_rules()
        self.assertIn("trouble and expense", models["105(1)"]["limitations"])
        for section in ("109(a)", "109(b)", "109(c)"):
            self.assertIn("joined 'and'", models[section]["limitations"])
            self.assertIn("do not decide", models[section]["limitations"])
        self.assertIn("typographical errors", models["115"]["limitations"])

    def test_cli_reports_mixture_and_independent_branches(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"mixture_under_95_2": True, "damage_arose_from_mixture": False}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "95(3)", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["condition_indicator"], "asserted_match")
            self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]},
                             {"incurred_separation_expenses": "unknown", "damage": "not_matched"})


if __name__ == "__main__":
    unittest.main()
