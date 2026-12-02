"""Regression tests for partial 2023 agency issue indicators."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


class AgencyEffectsAuditTests(unittest.TestCase):
    @staticmethod
    def branch_map(section, facts):
        report = analyze(facts, section=section)
        return report, {b["id"]: b for b in report["branch_indicators"]}

    def test_notice_and_damage_are_independent_issues(self):
        for event, damage in itertools.product((True, False, None), repeat=2):
            facts = {"party_revokes_or_renounces_agency": event, "other_party_suffered_damage": damage}
            report, branches = self.branch_map("139", facts)
            indicator = {True: "asserted_match", False: "not_matched", None: "unknown"}
            expected_damage = False if event is False or damage is False else None if event is None or damage is None else True
            with self.subTest(facts=facts):
                self.assertEqual(report["condition_indicator"], indicator[event])
                self.assertEqual(branches["reasonable_notice"]["indicator"], indicator[event])
                self.assertEqual(branches["damage_suffered"]["indicator"], indicator[expected_damage])
                self.assertIn("not verified facts", report["branch_notice"])
                self.assertIn("not determined", report["summary"])
        self.assertIn("does not expressly make making good damage conditional", available_rules()["139"]["limitations"])

    def test_diligence_skill_and_notice_are_contextual_issues(self):
        labels = {True: "asserted_match", False: "not_matched", None: "unknown"}
        for business, notice in itertools.product((True, False, None), repeat=2):
            facts = {"agent_conducts_agency_business": business,
                     "principal_has_notice_of_agent_lack_of_skill": notice}
            report, branches = self.branch_map("145(1)", facts)
            combined = False if business is False or notice is False else None if business is None or notice is None else True
            with self.subTest(facts=facts):
                self.assertEqual(report["condition_indicator"], labels[business])
                self.assertEqual(branches["reasonable_diligence_issue"]["indicator"], labels[business])
                self.assertEqual(branches["similar_business_skill_issue"]["indicator"], labels[business])
                self.assertEqual(branches["notice_qualification_issue"]["indicator"], labels[combined])
                self.assertIn("does not decide", report["rule"]["limitations"])
                self.assertIn("scope and effect", branches["notice_qualification_issue"]["source_effect_if_applicable"])
        report, branches = self.branch_map("145(1)", {"agent_conducts_agency_business": True})
        self.assertEqual(branches["notice_qualification_issue"]["indicator"], "unknown")
        self.assertEqual(report["condition_indicator"], "asserted_match")

    def test_repudiation_issues_keep_common_qualifications(self):
        keys = ("agent_dealt_on_own_account_in_agency_business", "agent_did_not_obtain_principal_consent",
                "agent_did_not_acquaint_principal_with_all_known_material_circumstances",
                "agent_dishonestly_concealed_material_fact", "agent_dealing_unfavourable_to_principal")
        labels = {True: "asserted_match", False: "not_matched", None: "unknown"}
        def all3(values):
            return False if False in values else None if None in values else True
        def any3(values):
            return True if True in values else None if None in values else False
        for values in itertools.product((True, False, None), repeat=5):
            facts = dict(zip(keys, values))
            report, branches = self.branch_map("148", facts)
            common = values[:3]
            with self.subTest(values=values):
                self.assertEqual(report["condition_indicator"], labels[all3((*common, any3(values[3:])))])
                self.assertEqual(branches["dishonest_concealment_issue"]["indicator"], labels[all3((*common, values[3]))])
                self.assertEqual(branches["unfavourable_dealing_issue"]["indicator"], labels[all3((*common, values[4]))])
                self.assertIn("introductory requirements", branches["dishonest_concealment_issue"]["source_effect_if_applicable"])
                self.assertIn("do not decide repudiation", report["rule"]["limitations"])

    def test_loss_profit_joined_wording_is_flagged(self):
        rule = available_rules()["144(2)"]
        self.assertIn("relationship between the conditions and effects requires review", rule["limitations"])
        self.assertIn("not a determination", rule["limitations"])

    def test_retention_categories_are_separate_not_deductions(self):
        base = {"agent_received_sums_on_principal_account_in_agency_business": True,
                "sum_due_to_agent_for_advances": False, "sum_due_to_agent_for_expenses": True}
        report, branches = self.branch_map("150(1)", base)
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertEqual({k: v["indicator"] for k, v in branches.items()},
                         {"advances": "not_matched", "expenses": "asserted_match", "remuneration": "unknown"})
        self.assertIn("do not decide", report["rule"]["limitations"])
        self.assertIn("no deduction is computed", report["rule"]["limitations"])
        _, branches = self.branch_map("150(1)", {**base, "agent_received_sums_on_principal_account_in_agency_business": False})
        self.assertTrue(all(branch["indicator"] == "not_matched" for branch in branches.values()))

    def test_contract_and_obligations_under_contract_are_separate_issues(self):
        indicator = {True: "asserted_match", False: "not_matched", None: "unknown"}
        for contract, obligations in itertools.product((True, False, None), repeat=2):
            facts = {"contract_entered_into_through_agent": contract,
                     "obligations_arise_from_agent_acts_under_contract": obligations}
            report, branches = self.branch_map("158", facts)
            conjunction = False if contract is False or obligations is False else None if contract is None or obligations is None else True
            with self.subTest(facts=facts):
                self.assertEqual(report["condition_indicator"], indicator[contract])
                self.assertEqual(branches["contract"]["indicator"], indicator[contract])
                self.assertEqual(branches["obligations_from_acts"]["indicator"], indicator[conjunction])
                self.assertIn("not verified facts", report["branch_notice"])
                self.assertIn("not determined", report["summary"])
        report, branches = self.branch_map("158", {"contract_entered_into_through_agent": True})
        self.assertEqual(branches["obligations_from_acts"]["indicator"], "unknown")
        self.assertIn("relationship between these issues requires review", report["rule"]["limitations"])
        self.assertIn("under the contract", branches["obligations_from_acts"]["source_effect_if_applicable"])

    def test_notice_and_information_do_not_infer_each_other(self):
        labels = {True: "asserted_match", False: "not_matched", None: "unknown"}
        for notice, information in itertools.product((True, False, None), repeat=2):
            facts = {"notice_given_to_agent_in_course_of_business_for_principal": notice,
                     "information_obtained_by_agent_in_course_of_business_for_principal": information}
            report, branches = self.branch_map("160", facts)
            either = True if notice is True or information is True else None if notice is None or information is None else False
            with self.subTest(facts=facts):
                self.assertEqual(report["condition_indicator"], labels[either])
                self.assertEqual(branches["notice_given"]["indicator"], labels[notice])
                self.assertEqual(branches["information_obtained"]["indicator"], labels[information])
                self.assertIn("not inferred", report["rule"]["limitations"])
                for branch in branches.values():
                    self.assertIn("third party", branch["source_effect_if_applicable"])

    def test_undisclosed_agency_preserves_both_effects_and_or_wording(self):
        facts = {"agent_entered_contract_with_person": True,
                 "person_does_not_know_other_is_agent": False,
                 "person_has_no_reason_to_believe_other_is_agent": True}
        report, branches = self.branch_map("162(1)", facts)
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertEqual(branches["principal_performance"]["indicator"], "asserted_match")
        self.assertEqual(branches["other_party_rights"]["indicator"], "asserted_match")
        self.assertIn("other party", branches["other_party_rights"]["source_effect_if_applicable"])
        self.assertIn("interpretation", report["rule"]["limitations"])
        _, branches = self.branch_map("162(1)", {"agent_entered_contract_with_person": True})
        self.assertTrue(all(branch["indicator"] == "unknown" for branch in branches.values()))

    def test_other_source_qualifications_are_visible(self):
        self.assertIn("not being entitled", available_rules()["167"]["possible_consequence"])
        self.assertIn("all categories", available_rules()["154"]["limitations"])
        self.assertIn("or does not have reason", available_rules()["162(1)"]["limitations"])

    def test_false_agency_requires_contract_performance_context(self):
        facts = {"person_held_out_as_agent": True, "person_acted_on_own_account_not_as_agent": True}
        self.assertEqual(analyze(facts, section="167")["condition_indicator"], "unknown")
        self.assertEqual(analyze({**facts, "performance_of_contract_in_question": False}, section="167")["condition_indicator"], "not_matched")
        self.assertEqual(analyze({**facts, "performance_of_contract_in_question": True}, section="167")["condition_indicator"], "asserted_match")

    def test_cli_reports_notice_without_inventing_damage(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"party_revokes_or_renounces_agency": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "139", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]},
                             {"reasonable_notice": "asserted_match", "damage_suffered": "unknown"})


if __name__ == "__main__":
    unittest.main()
