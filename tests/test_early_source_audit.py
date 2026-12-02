"""Regression checks against the 2023 Cap. 284 issue-checklist wording.

Not a substitute for legal review or proof of legal correctness.
"""
import unittest

from contract_reasoner.reasoning import analyze, available_rules


class EarlyProvisionAuditTests(unittest.TestCase):
    def indicator(self, section, facts):
        result = analyze(facts, section=section)
        self.assertIn("Cap. 284", result["rule"]["citation"])
        self.assertIn("legal consequence is not determined", result["summary"])
        return result["condition_indicator"]

    def test_six_one_prescribed_manner_is_exception_not_automatic_acceptance(self):
        base = {"acceptance_absolute": True, "acceptance_unqualified": True}
        self.assertEqual(self.indicator("6(1)", base), "unknown")
        self.assertEqual(self.indicator("6(1)", {**base, "manner_prescribed": True}), "asserted_match")
        self.assertEqual(self.indicator("6(1)", {**base, "no_manner_prescribed": True, "manner_usual_and_reasonable": True}), "asserted_match")
        self.assertEqual(self.indicator("6(1)", {**base, "manner_prescribed": False, "no_manner_prescribed": True, "manner_usual_and_reasonable": False}), "not_matched")
        self.assertIn("does not determine", available_rules()["6(1)"]["limitations"])
        with self.assertRaises(ValueError):
            analyze({"manner_prescribed": True, "no_manner_prescribed": True}, section="6(1)")
        # Former assertions about subsections 6(2)–(3) are not silently ignored.
        for removed in ("acceptance_in_prescribed_manner", "offeror_deemed_to_accept_manner_under_6_3"):
            with self.subTest(removed=removed), self.assertRaises(ValueError):
                analyze({removed: True}, section="6(1)")

    def test_nine_one_has_three_valued_condition_and_historical_unchanged(self):
        keys = available_rules()["9(1)"]["elements"]
        self.assertEqual(self.indicator("9(1)", {}), "unknown")
        self.assertEqual(self.indicator("9(1)", {key: True for key in keys}), "asserted_match")
        self.assertEqual(self.indicator("9(1)", {"agreement": False}), "not_matched")
        self.assertIsNone(analyze({}, "2010-05-28")["condition_indicator"])

    def test_section_seventeen_preserves_unusual_void_wording(self):
        key = "contract_entered_due_to_mistake_about_ugandan_law"
        self.assertEqual(self.indicator("17", {}), "unknown")
        self.assertEqual(self.indicator("17", {key: False}), "not_matched")
        self.assertEqual(self.indicator("17", {key: True}), "asserted_match")
        model = available_rules()["17"]
        self.assertIn("is void", model["possible_consequence"])
        self.assertIn("verification", model["limitations"])

    def test_section_twenty_two_assesses_both_uncertainty_conditions(self):
        first, second = "meaning_not_certain", "meaning_not_capable_of_being_made_certain"
        self.assertEqual(self.indicator("22", {first: True}), "unknown")
        self.assertEqual(self.indicator("22", {first: True, second: True}), "asserted_match")
        self.assertEqual(self.indicator("22", {first: True, second: False}), "not_matched")
        self.assertIn("void", available_rules()["22"]["possible_consequence"])

    def test_twenty_four_two_models_source_alternatives_without_inference(self):
        contract = "contract_to_do_act"
        after = "act_becomes_impossible_or_unlawful_after_contract"
        event = "act_becomes_impossible_or_unlawful_due_to_event_promisor_could_not_prevent"
        self.assertEqual(self.indicator("24(2)", {contract: True}), "unknown")
        self.assertEqual(self.indicator("24(2)", {contract: True, after: True}), "asserted_match")
        self.assertEqual(self.indicator("24(2)", {contract: True, after: False, event: True}), "asserted_match")
        self.assertEqual(self.indicator("24(2)", {contract: True, after: False, event: False}), "not_matched")
        self.assertEqual(self.indicator("24(2)", {contract: False, event: True}), "not_matched")
        self.assertIn("legal construction require review", available_rules()["24(2)"]["limitations"])

    def test_lapse_preserves_construction_warning(self):
        self.assertIn("legal review", available_rules()["5(b)"]["limitations"])
        self.assertEqual(self.indicator("5(b)", {"prescribed_time_lapsed": True}), "asserted_match")
        self.assertEqual(self.indicator("5(b)", {"no_time_prescribed": True, "reasonable_time_lapsed": True}), "unknown")


if __name__ == "__main__":
    unittest.main()
