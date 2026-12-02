"""2023 Cap. 284 guarantee wording regression checks; not legal review."""
import unittest

from contract_reasoner.reasoning import analyze, available_rules


class GuaranteeSourceAuditTests(unittest.TestCase):
    def indicator(self, section, facts):
        report = analyze(facts, section=section)
        self.assertIn("Cap. 284", report["rule"]["citation"])
        self.assertIn("legal consequence is not determined", report["summary"])
        return report["condition_indicator"]

    def test_extent_does_not_assume_positive_principal_debtor_liability(self):
        base = {"contract_of_guarantee": True}
        self.assertEqual(self.indicator("70(1)", base), "unknown")
        self.assertEqual(self.indicator("70(1)", {**base, "contract_does_not_provide_otherwise": True}), "asserted_match")
        self.assertEqual(self.indicator("70(1)", {**base, "contract_does_not_provide_otherwise": False}), "not_matched")
        model = available_rules()["70(1)"]
        self.assertIn("not assumed positive, zero, or determined", model["limitations"])
        with self.assertRaises(ValueError):
            analyze({"principal_debtor_liable": True}, section="70(1)")
        self.assertEqual(self.indicator("70(2)", base), "unknown")

    def test_equal_contribution_does_not_require_unpaid_debt_for_whole_debt_branch(self):
        base = {"co_guarantors_for_same_debt_or_duty": True}
        self.assertEqual(self.indicator("85", base), "unknown")
        self.assertEqual(self.indicator("85", {**base, "no_contract_to_contrary": True}), "asserted_match")
        self.assertEqual(self.indicator("85", {**base, "no_contract_to_contrary": False}), "not_matched")
        model = available_rules()["85"]
        self.assertIn("whole debt or the part remaining unpaid", model["possible_consequence"])
        self.assertIn("does not require an unpaid-debt assertion as a blanket prerequisite", model["limitations"])
        with self.assertRaises(ValueError):
            analyze({"whole_or_part_of_debt_unpaid_by_principal_debtor": True}, section="85")

    def test_misrepresentation_and_nonjoining_preserve_statutory_outcomes(self):
        self.assertIn("void", available_rules()["82"]["possible_consequence"])
        self.assertIn("not valid", available_rules()["83"]["possible_consequence"])
        facts = {"guarantee_obtained_by_misrepresentation": True,
                 "misrepresentation_concerns_material_part_of_transaction": True,
                 "misrepresentation_made_by_creditor": True}
        self.assertEqual(self.indicator("82", facts), "asserted_match")
        facts = {"guarantee_given_on_contract_creditor_not_to_act_until_other_joins": True}
        self.assertEqual(self.indicator("83", facts), "unknown")
        self.assertEqual(self.indicator("83", {**facts, "other_person_did_not_join": True}), "asserted_match")
        self.assertEqual(self.indicator("83", {**facts, "other_person_did_not_join": False}), "not_matched")

    def test_release_and_primary_liability_wording(self):
        self.assertIn("does not affect", available_rules()["72"]["possible_consequence"])
        self.assertIn("does not discharge the other", available_rules()["78"]["possible_consequence"])
        self.assertIn("responsibility", available_rules()["78"]["possible_consequence"])
        for field in ("creditor_compromises_with_debtor", "creditor_promises_debtor_time", "creditor_promises_not_to_sue_debtor"):
            self.assertIn("that contract", available_rules()["75"]["elements"][field])


if __name__ == "__main__":
    unittest.main()
