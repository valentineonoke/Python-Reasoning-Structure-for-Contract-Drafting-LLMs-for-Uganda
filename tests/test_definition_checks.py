"""Definition clause issue checks and conservative inventory classifications."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from contract_reasoner.coverage import section_index
from contract_reasoner.definition_checks import analyze_definition, available_definition_checks
from contract_reasoner.provision_index import provision_status


class DefinitionChecksTests(unittest.TestCase):
    def test_first_alternative_and_three_valued_logic(self):
        key = "positive_assertion_unwarranted_by_makers_information"
        false = "assertion_not_true"
        belief = "maker_believes_untrue_assertion_to_be_true"
        def check(facts):
            return analyze_definition(facts, "misrepresentation(a)")["condition_indicator"]
        self.assertEqual(check({}), "unknown")
        self.assertEqual(check({key: True}), "asserted_match")
        self.assertEqual(check({key: False, false: True}), "unknown")
        self.assertEqual(check({key: False, false: True, belief: True}), "asserted_match")
        self.assertEqual(check({key: False, false: False}), "not_matched")

    def test_b_requires_non_deception_and_causal_advantage(self):
        facts = {key: True for key in available_definition_checks()["misrepresentation(b)"]["elements"]}
        self.assertEqual(analyze_definition(facts, "misrepresentation(b)")["condition_indicator"], "asserted_match")
        facts["advantage_gained_by_misleading"] = False
        self.assertEqual(analyze_definition(facts, "misrepresentation(b)")["condition_indicator"], "not_matched")
        del facts["advantage_gained_by_misleading"]
        self.assertEqual(analyze_definition(facts, "misrepresentation(b)")["condition_indicator"], "unknown")

    def test_c_never_requires_innocence(self):
        facts = {k: True for k in available_definition_checks()["misrepresentation(c)"]["elements"]}
        self.assertEqual(len(facts), 2)
        self.assertEqual(analyze_definition(facts, "misrepresentation(c)")["condition_indicator"], "asserted_match")

    def test_provenance_validation_and_non_interchangeability(self):
        for check in available_definition_checks().values():
            self.assertIn(check["section"], ("1", "67", "87", "117"))
            self.assertIn("Cap. 284, s. " + check["section"] + ", definition of " + check["term"], check["citation"])
            scopes = {"1": "Act-wide unless the context otherwise requires", "67": "Part VIII, unless the context otherwise requires", "87": "Part IX, unless the context otherwise requires", "117": "Part X, unless the context otherwise requires"}
            self.assertEqual(check["scope"], scopes[check["section"]])
            self.assertEqual(check["review_status"], "unreviewed_partial_checklist")
        with self.assertRaises(ValueError):
            available_definition_checks("2010-05-28")
        with self.assertRaises(ValueError):
            analyze_definition({"assertion_not_true": 1}, "misrepresentation(a)")
        with self.assertRaises(ValueError):
            analyze_definition({"wrong": True}, "misrepresentation(a)")
        with self.assertRaises(ValueError):
            analyze_definition({}, "1(a)")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            facts = Path(directory) / "facts.json"
            facts.write_text('{"party_to_agreement_mistaken_as_to_substance_of_subject": true, "conduct_caused_party_to_make_mistake": true}')
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze-definition", "--check", "misrepresentation(c)", "--facts", str(facts)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["condition_indicator"], "asserted_match")

    def test_parent_and_definition_inventory(self):
        sections = section_index()
        for number in (1, 67, 87, 117):
            item = sections[number - 1]["provision_inventory"]["provisions"][0]
            self.assertEqual(item["status"], "definitions_partially_formalized")
            self.assertIsNone(item["checklist"])
        self.assertEqual(len(sections[0]["definition_checklists"]), 21)
        terms = {item["term"]: item for item in sections[0]["definition_term_inventory"]}
        self.assertEqual(terms["acceptance"]["checklists"], ["s1:acceptance"])
        self.assertEqual(terms["misrepresentation"]["checklists"], ["misrepresentation(a)", "misrepresentation(b)", "misrepresentation(c)"])
        self.assertEqual(terms["currency point"]["status"], "paraphrased_only")
        self.assertEqual(terms["voidable contract"]["status"], "partial_checklist")
        self.assertEqual(len(sections[66]["definition_checklists"]), 7)
        self.assertTrue(all(x["status"] == "partial_checklist" for x in sections[66]["definition_term_inventory"]))
        for number, count in ((87, 6), (117, 3)):
            self.assertEqual(len(sections[number - 1]["definition_checklists"]), count)
            self.assertTrue(all(x["status"] == "partial_checklist" for x in sections[number - 1]["definition_term_inventory"]))
        for number in (1, 67, 87, 117):
            section = sections[number - 1]
            for identifier in section["definition_checklists"]:
                self.assertEqual(available_definition_checks()[identifier]["section"], str(number))
        for number, parent in ((3, "3(2)"), (3, "3(3)"), (21, "21(2)"), (21, "21(2)(a)"), (68, "68"), (109, "109"), (112, "112(1)")):
            inventory = sections[number - 1]["provision_inventory"]["provisions"]
            item = next(i for i in inventory if i["provision"] == parent)
            self.assertEqual(item["status"], "structural_parent_with_child_checklists")
            self.assertIsNone(item["checklist"])
            self.assertTrue(item["child_checklists"])
        item = next(i for i in provision_status(3, {"3(2)(a)"})["provisions"] if i["provision"] == "3(2)")
        self.assertEqual(item["status"], "indexed_only")


class SectionOneTermChecksTests(unittest.TestCase):
    def indicator(self, check, facts):
        return analyze_definition(facts, "s1:" + check)["condition_indicator"]

    def test_offer_and_acceptance_are_not_automatically_linked(self):
        facts = {"willingness_to_do_or_abstain": True, "willingness_signified_to_another": True}
        self.assertEqual(self.indicator("offer", facts), "unknown")
        self.assertEqual(self.indicator("offer", {**facts, "view_to_obtaining_assent": True}), "asserted_match")
        self.assertEqual(self.indicator("acceptance", {"assent_to_offer": True}), "unknown")
        self.assertEqual(self.indicator("acceptance", {"assent_to_offer": True, "assent_by_person_to_whom_offer_was_made": False}), "not_matched")
        self.assertEqual(self.indicator("promise", {}), "unknown")

    def test_coercion_branches_and_required_common_conditions(self):
        base = {"conduct_to_prejudice_of_any_person": True, "intention_to_cause_person_to_enter_agreement": True}
        for key in ("commission_of_act_forbidden_under_any_law", "threat_to_commit_act_forbidden_under_any_law", "unlawful_detention_of_property", "threat_to_detain_property"):
            with self.subTest(branch=key):
                self.assertEqual(self.indicator("coercion", {**base, key: True}), "asserted_match")
                self.assertEqual(self.indicator("coercion", {**base, key: True, "intention_to_cause_person_to_enter_agreement": False}), "not_matched")
        self.assertEqual(self.indicator("coercion", base), "unknown")

    def test_consideration_definitions_remain_distinct(self):
        self.assertEqual(self.indicator("consideration", {"right_interest_profit_or_benefit_accrues_to_one_party": True}), "asserted_match")
        self.assertEqual(self.indicator("consideration", {"right_interest_profit_or_benefit_accrues_to_one_party": False}), "unknown")
        base = {"at_promisors_desire": True, "actor_is_promisee_or_other_person": True}
        for action in ("actor_does_something", "actor_abstains_from_doing_something", "actor_promises_to_do_something", "actor_promises_to_abstain_from_doing_something"):
            with self.subTest(action=action):
                self.assertEqual(self.indicator("consideration_for_a_promise", {**base, action: True}), "asserted_match")
                self.assertEqual(self.indicator("consideration_for_a_promise", {**base, action: True, "at_promisors_desire": False}), "not_matched")

    def test_mercantile_authority_branches_require_ordinary_course(self):
        for key in ("authority_to_sell_goods", "authority_to_consign_goods_for_sale", "authority_to_buy_goods", "authority_to_raise_money_on_security_of_goods"):
            with self.subTest(authority=key):
                self.assertEqual(self.indicator("mercantile_agent", {key: True}), "unknown")
                self.assertEqual(self.indicator("mercantile_agent", {key: True, "authority_in_ordinary_course_of_business": True}), "asserted_match")
                self.assertEqual(self.indicator("mercantile_agent", {key: True, "authority_in_ordinary_course_of_business": False}), "not_matched")

    def test_negated_legal_assertion_is_not_inferred_from_unknown(self):
        self.assertEqual(self.indicator("void_agreement", {"agreement_exists": True}), "unknown")
        self.assertEqual(self.indicator("void_agreement", {"agreement_exists": True, "agreement_not_enforceable_by_law": True}), "asserted_match")
        self.assertEqual(self.indicator("contract", {"agreement_exists": True, "agreement_enforceable_by_law": False}), "not_matched")

    def test_all_checklists_reference_real_elements_and_are_isolated(self):
        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            self.assertEqual(len(condition), 1)
            op, children = next(iter(condition.items()))
            self.assertIn(op, ("all", "any"))
            self.assertTrue(children)
            return set().union(*(leaves(child) for child in children))
        for identifier, model in available_definition_checks().items():
            with self.subTest(identifier=identifier):
                self.assertEqual(leaves(model["condition"]), set(model["elements"]))
                self.assertEqual(analyze_definition({}, identifier)["condition_indicator"], "unknown")
                facts = {key: True for key in model["elements"]}
                self.assertEqual(analyze_definition(facts, identifier)["condition_indicator"], "asserted_match")
        altered = available_definition_checks()
        altered["s1:offer"]["elements"].clear()
        altered["s1:offer"]["condition"]["all"].clear()
        self.assertTrue(available_definition_checks()["s1:offer"]["elements"])
        self.assertTrue(available_definition_checks()["s1:offer"]["condition"]["all"])


class PartEightDefinitionChecksTests(unittest.TestCase):
    def indicator(self, check, facts):
        return analyze_definition(facts, "s67:" + check)["condition_indicator"]

    def test_guarantee_alternatives_do_not_infer_default_or_enforceability(self):
        base = {"contract_exists": True}
        self.assertEqual(self.indicator("contract_of_guarantee", base), "unknown")
        for branch in ("promise_to_perform_a_promise_on_third_party_default", "promise_to_discharge_third_party_liability_on_default"):
            with self.subTest(branch=branch):
                self.assertEqual(self.indicator("contract_of_guarantee", {**base, branch: True}), "asserted_match")
                self.assertEqual(self.indicator("contract_of_guarantee", {**base, branch: True, "contract_exists": False}), "not_matched")
        model = available_definition_checks()["s67:contract_of_guarantee"]
        self.assertIn("oral or written", model["limitations"])
        self.assertIn("9(6)", model["limitations"])
        self.assertNotIn("default_has_occurred", model["elements"])

    def test_indemnity_is_distinct_from_contract_of_indemnity(self):
        base = {"contract_exists": True}
        for branch in ("promise_to_save_other_party_from_loss_caused_by_promisor_conduct", "promise_to_save_other_party_from_loss_caused_by_other_person_conduct"):
            with self.subTest(branch=branch):
                self.assertEqual(self.indicator("contract_of_indemnity", {**base, branch: True}), "asserted_match")
                self.assertEqual(self.indicator("contract_of_indemnity", {branch: True}), "unknown")
        model = available_definition_checks()["s67:indemnity"]
        self.assertEqual(self.indicator("indemnity", {key: True for key in model["elements"]}), "asserted_match")
        self.assertNotIn("actual_loss_occurred", model["elements"])
        self.assertIn("9(6)", available_definition_checks()["s67:contract_of_indemnity"]["limitations"])

    def test_continuing_and_participant_labels_do_not_assume_relationship(self):
        self.assertEqual(self.indicator("continuing_guarantee", {"guarantee_extends_to_series_of_transactions": True}), "unknown")
        self.assertEqual(self.indicator("continuing_guarantee", {"guarantee_exists": True, "guarantee_extends_to_series_of_transactions": True}), "asserted_match")
        for identifier in ("creditor", "guarantor", "principal_debtor"):
            self.assertEqual(self.indicator(identifier, {}), "unknown")
        self.assertEqual(self.indicator("principal_debtor", {"guarantee_given_in_respect_of_persons_default": True}), "asserted_match")

    def test_named_documents_inclusive_and_voidable_partial(self):
        model = available_definition_checks()["s1:documents_of_title_to_goods"]
        for key in model["elements"]:
            with self.subTest(key=key):
                self.assertEqual(analyze_definition({key: True}, "s1:documents_of_title_to_goods")["condition_indicator"], "asserted_match")
        all_false = {key: False for key in model["elements"]}
        report = analyze_definition(all_false, "s1:documents_of_title_to_goods")
        self.assertEqual(report["condition_indicator"], "not_matched")
        self.assertIn("does not rule out", report["notice"])
        self.assertIn("inclusive", model["limitations"])
        model = available_definition_checks()["s1:voidable_contract_option"]
        self.assertIn("ceasing to be enforceable", model["limitations"])
        self.assertEqual(analyze_definition({"agreement_enforceable_at_option_of_one_party": True}, "s1:voidable_contract_option")["condition_indicator"], "unknown")

    def test_part_eight_cli_and_edition_rejection(self):
        proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "definition-checks", "--check", "s67:contract_of_guarantee"], text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        check = json.loads(proc.stdout)["definition_checks"]["s67:contract_of_guarantee"]
        self.assertEqual(check["section"], "67")
        self.assertIn("Part VIII", check["scope"])
        proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "definition-checks", "--version", "2010-05-28"], text=True, capture_output=True)
        self.assertNotEqual(proc.returncode, 0)


class BailmentPledgeAndAgencyDefinitionsTests(unittest.TestCase):
    def indicator(self, check, facts):
        return analyze_definition(facts, check)["condition_indicator"]

    def test_bailment_requires_delivery_purpose_and_conditional_contract(self):
        base = {"goods_delivered_by_one_person_to_another": True, "delivery_for_some_purpose": True}
        returns = "contract_to_return_goods_when_purpose_accomplished"
        disposal = "contract_to_dispose_of_goods_on_deliverers_direction_when_purpose_accomplished"
        self.assertEqual(self.indicator("s87:bailment", base), "unknown")
        for branch in (returns, disposal):
            with self.subTest(branch=branch):
                self.assertEqual(self.indicator("s87:bailment", {**base, branch: True}), "asserted_match")
                self.assertEqual(self.indicator("s87:bailment", {**base, branch: True, "delivery_for_some_purpose": False}), "not_matched")
        self.assertEqual(self.indicator("s87:bailment", {**base, returns: False, disposal: False}), "not_matched")
        model = available_definition_checks()["s87:bailment"]
        self.assertIn("Sections 88 and 89", model["limitations"])
        self.assertNotIn("purpose_has_been_accomplished", model["elements"])

    def test_pledge_requires_bailment_and_either_security_purpose(self):
        for branch in ("bailment_as_security_for_payment_of_debt", "bailment_as_security_for_performance_of_promise"):
            with self.subTest(branch=branch):
                self.assertEqual(self.indicator("s87:pledge", {branch: True}), "unknown")
                self.assertEqual(self.indicator("s87:pledge", {branch: True, "bailment_of_goods": True}), "asserted_match")
                self.assertEqual(self.indicator("s87:pledge", {branch: True, "bailment_of_goods": False}), "not_matched")
        self.assertEqual(self.indicator("s87:pledgee", {}), "unknown")
        self.assertEqual(self.indicator("s87:pledgor", {"person_gives_pledge_to_another": True}), "asserted_match")
        self.assertIn("section 88", available_definition_checks()["s87:bailee"]["limitations"].lower())
        self.assertIn("section 88", available_definition_checks()["s87:bailor"]["limitations"].lower())

    def test_agent_and_principal_have_distinct_alternatives(self):
        checks = {
            "s117:agent": ("person_employed_by_principal_to_do_act_for_principal", "person_employed_by_principal_to_represent_in_dealing_with_third_person"),
            "s117:principal": ("person_employs_agent_to_do_act_for_person", "person_employs_agent_to_represent_in_dealing_with_third_person"),
        }
        for identifier, branches in checks.items():
            self.assertEqual(self.indicator(identifier, {}), "unknown")
            for branch in branches:
                with self.subTest(identifier=identifier, branch=branch):
                    self.assertEqual(self.indicator(identifier, {branch: True}), "asserted_match")
            self.assertEqual(self.indicator(identifier, {key: False for key in branches}), "not_matched")
            self.assertIn("does not", available_definition_checks()[identifier]["limitations"])

    def test_subagent_requires_employment_and_control_by_same_agent(self):
        employed = "person_employed_by_agent"
        control = "person_acts_under_same_agent_control_in_business_of_agency"
        self.assertEqual(self.indicator("s117:sub_agent", {employed: True}), "unknown")
        self.assertEqual(self.indicator("s117:sub_agent", {employed: True, control: True}), "asserted_match")
        self.assertEqual(self.indicator("s117:sub_agent", {employed: True, control: False}), "not_matched")
        self.assertIn("does not require lawful or proper appointment", available_definition_checks()["s117:sub_agent"]["limitations"])

    def test_scope_citation_edition_cli_and_no_automatic_propagation(self):
        from contract_reasoner.reasoning import analyze
        for identifier, section, scope in (("s87:bailment", "87", "Part IX"), ("s117:agent", "117", "Part X")):
            model = available_definition_checks()[identifier]
            self.assertEqual(model["section"], section)
            self.assertIn("Cap. 284, s. " + section, model["citation"])
            self.assertIn(scope, model["scope"])
            with self.assertRaises(ValueError):
                analyze_definition({}, identifier, version_date="2010-05-28")
        self.assertTrue(all(check["value"] is None for check in analyze({}, section="88")["checks"]))
        proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "definition-checks", "--check", "s117:agent"], text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        model = json.loads(proc.stdout)["definition_checks"]["s117:agent"]
        self.assertEqual(model["section"], "117")
        self.assertIn("Part X", model["scope"])


if __name__ == "__main__":
    unittest.main()
