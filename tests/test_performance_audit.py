"""Targeted, non-authoritative 2023 Cap. 284 source-audit regressions."""
import unittest

from contract_reasoner.reasoning import analyze, available_rules


class PerformanceSourceAuditTests(unittest.TestCase):
    def indicator(self, section, facts):
        report = analyze(facts, section=section)
        self.assertIn("Cap. 284", report["rule"]["citation"])
        self.assertIn("legal consequence is not determined", report["summary"])
        return report["condition_indicator"]

    def test_performance_order_express_branch(self):
        base = {"contract_contains_reciprocal_promises": True, "contract_expressly_fixes_order": True}
        self.assertEqual(self.indicator("43", base), "unknown")
        self.assertEqual(self.indicator("43", {**base, "performance_in_expressly_fixed_order": True}), "asserted_match")
        self.assertEqual(self.indicator("43", {**base, "performance_in_expressly_fixed_order": False, "contract_does_not_expressly_fix_order": False}), "not_matched")
        self.assertEqual(self.indicator("43", {**base, "contract_contains_reciprocal_promises": False}), "not_matched")

    def test_performance_order_nature_branch_and_conflicts(self):
        base = {"contract_contains_reciprocal_promises": True, "contract_does_not_expressly_fix_order": True}
        self.assertEqual(self.indicator("43", base), "unknown")
        self.assertEqual(self.indicator("43", {**base, "performance_in_order_required_by_transaction_nature": True}), "asserted_match")
        self.assertEqual(self.indicator("43", {**base, "performance_in_order_required_by_transaction_nature": False, "contract_expressly_fixes_order": False}), "not_matched")
        with self.assertRaises(ValueError):
            analyze({**base, "contract_expressly_fixes_order": True}, section="43")

    def test_payment_discretion_does_not_require_creditor_selection(self):
        base = {"debtor_made_payment": True, "debtor_did_not_indicate_debt": True, "no_circumstances_indicate_debt": True}
        eligible = "lawful_debt_actually_due_and_payable_by_debtor"
        self.assertEqual(self.indicator("48", base), "unknown")
        self.assertEqual(self.indicator("48", {**base, eligible: True}), "asserted_match")
        self.assertEqual(self.indicator("48", {**base, eligible: False}), "not_matched")
        self.assertEqual(self.indicator("48", {**base, eligible: True, "debtor_made_payment": False}), "not_matched")
        model = available_rules()["48"]
        self.assertIn("creditor's selection is not a prerequisite", model["limitations"])
        self.assertNotIn("creditor_selected_lawful_due_payable_debt", model["elements"])
        with self.assertRaises(ValueError):
            analyze({"creditor_selected_lawful_due_payable_debt": True}, section="48")

    def test_non_gratuitous_benefit_and_compensation_exception_are_distinct(self):
        base = {"person_lawfully_did_or_delivered_thing_for_another": True, "not_intended_gratuitously": True}
        self.assertEqual(self.indicator("57(1)", base), "unknown")
        self.assertEqual(self.indicator("57(1)", {**base, "other_person_enjoyed_benefit": True}), "asserted_match")
        self.assertEqual(self.indicator("57(2)", {}), "unknown")
        no_opportunity = "person_sought_to_be_charged_had_no_opportunity_to_accept_or_reject"
        self.assertEqual(self.indicator("57(2)", {no_opportunity: True}), "asserted_match")
        self.assertEqual(self.indicator("57(2)", {no_opportunity: False}), "not_matched")
        self.assertIn("not restoration", available_rules()["57(2)"]["limitations"])
        with self.assertRaises(ValueError):
            analyze({"person_sought_to_be_charged_had_opportunity_to_accept_or_reject": True}, section="57(1)")

    def test_source_wording_in_55_is_not_silently_resolved(self):
        report = analyze({}, section="55")
        self.assertIn("to perform the promise", report["rule"]["limitations"])
        self.assertIn("not silently corrected", report["rule"]["limitations"])
        self.assertEqual(report["condition_indicator"], "unknown")


if __name__ == "__main__":
    unittest.main()
