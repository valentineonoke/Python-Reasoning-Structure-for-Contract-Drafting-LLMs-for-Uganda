"""Contingent-contract source regressions; assertions are not legal findings."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


STATUS = {True: "asserted_match", False: "not_matched", None: "unknown"}


def and_value(a, b):
    return False if a is False or b is False else None if a is None or b is None else True


def or_value(values):
    return True if True in values else None if None in values else False


class ContingencySourceAuditTests(unittest.TestCase):
    def test_event_not_happened_is_independent_of_happened_and_impossible(self):
        base = {"contract_contingent_on_uncertain_future_event_happening": True}
        report = analyze({**base, "event_has_not_happened": True}, section="27")
        branches = {item["id"]: item for item in report["branch_indicators"]}
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertEqual(branches["event_not_happened"]["indicator"], "asserted_match")
        self.assertEqual(branches["event_happened"]["indicator"], "unknown")
        self.assertEqual(branches["event_impossible"]["indicator"], "unknown")
        self.assertIn("not be enforced", branches["event_not_happened"]["source_effect_if_applicable"])
        report = analyze({**base, "event_has_happened": False}, section="27")
        self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]}["event_not_happened"], "unknown")
        report = analyze({**base, "event_has_not_happened": True, "event_has_become_impossible": True}, section="27")
        self.assertEqual([b["indicator"] for b in report["branch_indicators"]].count("asserted_match"), 2)
        with self.assertRaisesRegex(ValueError, "conflicting fact assertions"):
            analyze({**base, "event_has_not_happened": True, "event_has_happened": True}, section="27")
        self.assertIn("same single event", report["rule"]["limitations"])

    def test_event_not_happening_enforcement_before_and_after_impossibility(self):
        keys = ("contract_contingent_on_uncertain_future_event_not_happening", "event_happening_has_become_impossible", "event_happening_has_not_become_impossible")
        for contract, impossible, not_impossible in itertools.product((True, False, None), repeat=3):
            facts = dict(zip(keys, (contract, impossible, not_impossible)))
            with self.subTest(facts=facts):
                if impossible is True and not_impossible is True:
                    with self.assertRaisesRegex(ValueError, "conflicting fact assertions"):
                        analyze(facts, section="28")
                    continue
                report = analyze(facts, section="28")
                branches = {b["id"]: b for b in report["branch_indicators"]}
                self.assertEqual(report["condition_indicator"], STATUS[and_value(contract, or_value((impossible, not_impossible)))])
                self.assertEqual(branches["event_impossible"]["indicator"], STATUS[and_value(contract, impossible)])
                self.assertEqual(branches["event_not_yet_impossible"]["indicator"], STATUS[and_value(contract, not_impossible)])
                self.assertIn("not determined", report["summary"])
                self.assertIn("not verified facts", report["branch_notice"])
        self.assertIn("not be enforced before", branches["event_not_yet_impossible"]["source_effect_if_applicable"])
        self.assertIn("other enforceability", branches["event_impossible"]["source_effect_if_applicable"])

    def test_fixed_time_branches_distinguish_event_timing_and_effect(self):
        rules = (("30(1)", "contract_contingent_on_event_happening_in_fixed_time", "event_impossible_before_time_expires", "impossible_before_expiry", "becomes void"),
                 ("30(2)", "contract_contingent_on_event_not_happening_in_fixed_time", "certain_before_expiry_event_will_not_happen", "certain_before_expiry", "enforcement"))
        for section, contract_key, early_key, early_branch, effect in rules:
            base = {contract_key: True}
            with self.subTest(section=section):
                report = analyze({**base, "time_expired_and_event_not_happened": False, early_key: True}, section=section)
                branches = {b["id"]: b for b in report["branch_indicators"]}
                self.assertEqual(branches["expired_without_event"]["indicator"], "not_matched")
                self.assertEqual(branches[early_branch]["indicator"], "asserted_match")
                self.assertIn(effect, branches[early_branch]["source_effect_if_applicable"])
                # These may describe events at different times, so no conflict is inferred.
                report = analyze({**base, "time_expired_and_event_not_happened": True, early_key: True}, section=section)
                self.assertTrue(all(b["indicator"] == "asserted_match" for b in report["branch_indicators"]))
                report = analyze(base, section=section)
                self.assertEqual(report["condition_indicator"], "unknown")
        self.assertIn("becomes void", available_rules()["30(1)"]["possible_consequence"])

    def test_source_effects_of_illegal_parts_are_not_conflated(self):
        rules = available_rules()
        self.assertIn("legal promise is a contract", rules["25"]["possible_consequence"])
        self.assertIn("illegal promise is a void agreement", rules["25"]["possible_consequence"])
        self.assertIn("only the legal part", rules["26"]["possible_consequence"])
        self.assertIn("other enforceability", rules["26"]["limitations"])

    def test_cli_reports_before_impossibility_without_guessing_after(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"contract_contingent_on_uncertain_future_event_not_happening": True,
                                        "event_happening_has_not_become_impossible": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "28", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]},
                             {"event_impossible": "unknown", "event_not_yet_impossible": "asserted_match"})


if __name__ == "__main__":
    unittest.main()
