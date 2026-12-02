"""Tests for scoped source-wording branches, not legal findings."""
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from contract_reasoner.reasoning import analyze, available_rules


class ConditionalBranchTests(unittest.TestCase):
    def test_shortfall_and_surplus_are_separately_identified(self):
        base = {"sale_undertaken_in_accordance_with_112_1_b": True}
        report = analyze({**base, "proceeds_less_than_amount_due": True}, section="112(2)")
        branch = {item["id"]: item for item in report["branch_indicators"]}
        self.assertEqual(branch["shortfall"]["indicator"], "asserted_match")
        self.assertEqual(branch["surplus"]["indicator"], "unknown")
        self.assertIn("not liable", branch["shortfall"]["source_effect_if_applicable"])
        self.assertIn("shall pay", branch["surplus"]["source_effect_if_applicable"])
        self.assertIn("not verified facts", report["branch_notice"])
        report = analyze({**base, "proceeds_less_than_amount_due": False, "proceeds_greater_than_amount_due": False}, section="112(2)")
        self.assertEqual(report["condition_indicator"], "not_matched")
        self.assertTrue(all(item["indicator"] == "not_matched" for item in report["branch_indicators"]))
        with self.assertRaises(ValueError):
            analyze({**base, "proceeds_less_than_amount_due": True, "proceeds_greater_than_amount_due": True}, section="112(2)")

    def test_section_twenty_seven_has_distinct_event_and_void_issue(self):
        base = {"contract_contingent_on_uncertain_future_event_happening": True}
        report = analyze({**base, "event_has_happened": True}, section="27")
        branch = {item["id"]: item for item in report["branch_indicators"]}
        self.assertEqual(branch["event_happened"]["indicator"], "asserted_match")
        self.assertEqual(branch["event_impossible"]["indicator"], "unknown")
        self.assertIn("other conditions", branch["event_happened"]["source_effect_if_applicable"])
        report = analyze({**base, "event_has_become_impossible": True}, section="27")
        branch = {item["id"]: item for item in report["branch_indicators"]}
        self.assertEqual(branch["event_impossible"]["indicator"], "asserted_match")
        self.assertIn("void", branch["event_impossible"]["source_effect_if_applicable"])
        with self.assertRaises(ValueError):
            analyze({**base, "event_has_happened": True, "event_has_become_impossible": True}, section="27")

    def test_all_three_valued_combinations_keep_branches_consistent_with_parent(self):
        mappings = (("112(2)", "sale_undertaken_in_accordance_with_112_1_b", "proceeds_less_than_amount_due", "proceeds_greater_than_amount_due"),
                    ("27", "contract_contingent_on_uncertain_future_event_happening", "event_has_happened", "event_has_become_impossible"))
        for section, *keys in mappings:
            for values in itertools.product((True, False, None), repeat=3):
                facts = dict(zip(keys, values))
                if values[1:] == (True, True):
                    continue
                with self.subTest(section=section, values=values):
                    report = analyze(facts, section=section)
                    statuses = [branch["indicator"] for branch in report["branch_indicators"]]
                    expected = "asserted_match" if "asserted_match" in statuses else "unknown" if "unknown" in statuses else "not_matched"
                    self.assertEqual(report["condition_indicator"], expected)
                    self.assertIn("not determined", report["summary"])

    def test_branch_definitions_use_only_declared_facts_and_are_detached(self):
        def leaves(expr):
            if isinstance(expr, str):
                return {expr}
            self.assertEqual(len(expr), 1)
            return set().union(*(leaves(child) for child in next(iter(expr.values()))))
        for section in ("27", "112(2)"):
            model = available_rules()[section]
            ids = set()
            for branch in model["branches"]:
                self.assertNotIn(branch["id"], ids)
                ids.add(branch["id"])
                self.assertTrue(leaves(branch["condition"]).issubset(model["elements"]))
            before = analyze({}, section=section)
            altered = analyze({}, section=section)
            altered["rule"]["branches"][0]["condition"]["all"].clear()
            altered["branch_indicators"][0]["indicator"] = "changed"
            self.assertEqual(before, analyze({}, section=section))
        self.assertNotIn("branch_indicators", analyze({}, section="111"))
        self.assertNotIn("branch_indicators", analyze({}, "2010-05-28"))

    def test_cli_exposes_branch_status_without_guessing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"sale_undertaken_in_accordance_with_112_1_b": True, "proceeds_greater_than_amount_due": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "112(2)", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            branches = {item["id"]: item["indicator"] for item in json.loads(proc.stdout)["branch_indicators"]}
            self.assertEqual(branches, {"shortfall": "unknown", "surplus": "asserted_match"})

    def test_other_goods_and_unremunerated_bailment_interpretation(self):
        base = {"pledgor_obtained_possession_of_pledged_goods_under_contract_voidable_under_15_1": True,
                "contract_not_rescinded_at_time_of_pledge": True, "pledgee_acted_in_good_faith": True,
                "pledgee_without_notice_of_defect_in_pledgor_title": True}
        self.assertEqual(analyze(base, section="114(4)")["condition_indicator"], "unknown")
        self.assertEqual(analyze({**base, "statutory_other_goods_reference_applies": False}, section="114(4)")["condition_indicator"], "not_matched")
        self.assertEqual(analyze({**base, "statutory_other_goods_reference_applies": True}, section="114(4)")["condition_indicator"], "asserted_match")
        self.assertIn("requiring legal review", available_rules()["114(4)"]["limitations"])
        self.assertIn("both stated activity alternatives", available_rules()["96"]["limitations"])


if __name__ == "__main__":
    unittest.main()
