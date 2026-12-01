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
            self.assertEqual(check["section"], "1")
            self.assertIn("Cap. 284, s. 1, definition of " + check["term"], check["citation"])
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
            self.assertEqual(item["status"], "definitions_partially_formalized" if number == 1 else "definitions_paraphrased_only")
            self.assertIsNone(item["checklist"])
        self.assertEqual(len(sections[0]["definition_checklists"]), 18)
        terms = {item["term"]: item for item in sections[0]["definition_term_inventory"]}
        self.assertEqual(terms["acceptance"]["checklists"], ["s1:acceptance"])
        self.assertEqual(terms["misrepresentation"]["checklists"], ["misrepresentation(a)", "misrepresentation(b)", "misrepresentation(c)"])
        self.assertEqual(terms["currency point"]["status"], "paraphrased_only")
        self.assertEqual(terms["voidable contract"]["status"], "paraphrased_only")
        self.assertTrue(all(x["status"] == "paraphrased_only" for x in sections[66]["definition_term_inventory"]))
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


if __name__ == "__main__":
    unittest.main()
