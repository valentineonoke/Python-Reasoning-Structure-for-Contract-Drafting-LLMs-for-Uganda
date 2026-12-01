"""Targeted regression tests for unreviewed Cap. 284 issue checklists."""
import unittest

from contract_reasoner.coverage import section_index
from contract_reasoner.reasoning import analyze, available_rules


class CitationAndInventoryTests(unittest.TestCase):
    def test_each_modeled_provision_cites_correct_edition(self):
        for provision, model in available_rules().items():
            with self.subTest(provision=provision):
                self.assertIn("Contracts Act, Cap. 284", model["citation"])
                self.assertIn("2023 revised edition", model["citation"])
                self.assertEqual(provision, model["section"])
        historical = analyze({}, version_date="2010-05-28")
        self.assertIn("Cap. 284", historical["act"]["citation"])
        self.assertIn("historical numbering", historical["rule"]["citation"])

    def test_inventory_distinguishes_context_and_unindexed_sections(self):
        sections = section_index()
        section9 = sections[8]["provision_inventory"]["provisions"]
        by_id = {x["provision"]: x for x in section9}
        self.assertEqual(by_id["9(2)"]["status"], "indexed_only")
        self.assertEqual(by_id["9(3)(a)"]["checklist"], "9(3)")
        self.assertEqual(sections[113]["provision_inventory"]["status"], "not_yet_indexed")
        section63 = {x["provision"]: x for x in sections[62]["provision_inventory"]["provisions"]}
        self.assertEqual(section63["63(2)(f)"]["status"], "indexed_only")
        self.assertEqual({x["provision"]: x for x in sections[12]["provision_inventory"]["provisions"]}["13(4)"]["status"], "indexed_only")


class ConsentAndValidityTests(unittest.TestCase):
    def assert_indicator(self, section, facts, expected):
        report = analyze(facts, section=section)
        self.assertEqual(report["condition_indicator"], expected)
        self.assertIn("not determined", report["summary"])
        self.assertIn("Cap. 284", report["rule"]["citation"])

    def test_free_consent_does_not_assume_absence_of_causes(self):
        facts = {"consent_exists": True, "not_caused_by_coercion": True,
                 "not_caused_by_undue_influence": True, "not_caused_by_fraud": True,
                 "not_caused_by_misrepresentation": True}
        self.assert_indicator("12", facts, "unknown")
        self.assert_indicator("12", {**facts, "not_caused_by_mistake": False}, "not_matched")
        self.assert_indicator("12", {**facts, "not_caused_by_mistake": True}, "asserted_match")

    def test_undue_influence_requires_position_and_use(self):
        facts = {"relationship_allows_domination": True}
        self.assert_indicator("13(1)", facts, "unknown")
        self.assert_indicator("13(1)", {**facts, "position_used_for_unfair_advantage": False}, "not_matched")
        self.assert_indicator("13(1)", {**facts, "position_used_for_unfair_advantage": True}, "asserted_match")
        self.assert_indicator("13(2)", {"fiduciary_relationship": True}, "asserted_match")

    def test_fraud_includes_actor_intent_and_enumerated_act(self):
        facts = {"actor_is_party_conniving_party_or_agent": True, "intent_to_deceive_other_party_or_agent": True,
                 "promise_without_intention_to_perform": True}
        self.assert_indicator("14(1)", facts, "asserted_match")
        self.assert_indicator("14(1)", {**facts, "actor_is_party_conniving_party_or_agent": False}, "not_matched")
        self.assert_indicator("14(2)", {"mere_silence_about_relevant_facts": True, "no_duty_to_speak": True}, "unknown")

    def test_recovery_exception_and_court_assertion(self):
        self.assert_indicator("18(2)", {"object_or_consideration_unlawful": True}, "unknown")
        self.assert_indicator("18(2)", {"object_or_consideration_unlawful": True, "no_section_18_2_recovery_exception": False}, "not_matched")
        self.assert_indicator("18(2)(a)", {"court_satisfied_ignorance_at_relevant_time": True}, "asserted_match")

    def test_no_consideration_exception_requires_every_element(self):
        values = {"agreement_in_writing": True, "registered_under_registration_of_documents_act": True,
                  "natural_love_and_affection": True}
        self.assert_indicator("19(1)(a)", values, "unknown")
        self.assert_indicator("19(1)(a)", {**values, "parties_in_near_relation": True}, "asserted_match")
        self.assert_indicator("19(1)(b)", {"promise_to_compensate_person": True,
                              "person_already_did_act_promisor_legally_compellable_to_do": True}, "asserted_match")

    def test_trade_restraint_checks_public_and_party_interests(self):
        facts = {"agreement_restrains_lawful_profession_trade_or_business": True,
                 "not_reasonable_as_to_parties": False}
        self.assert_indicator("20(1)", facts, "unknown")
        self.assert_indicator("20(1)", {**facts, "not_reasonable_as_to_public": True}, "asserted_match")
        self.assert_indicator("20(1)", {**facts, "not_reasonable_as_to_public": False}, "not_matched")

    def test_arbitration_saving_not_automatic_for_every_arbitration(self):
        facts = {"two_or_more_agree_future_disputes_to_arbitration": True}
        self.assert_indicator("21(2)(a)(i)", facts, "unknown")
        self.assert_indicator("21(2)(a)(i)", {**facts, "only_arbitral_amount_recoverable_for_referred_dispute": True}, "asserted_match")

    def test_contingency_alternatives_and_scope(self):
        facts = {"contract_contingent_on_event_happening_in_fixed_time": True,
                 "time_expired_and_event_not_happened": False}
        self.assert_indicator("30(1)", facts, "unknown")
        self.assert_indicator("30(1)", {**facts, "event_impossible_before_time_expires": True}, "asserted_match")
        self.assert_indicator("30(2)", {"contract_contingent_on_event_not_happening_in_fixed_time": True,
                              "certain_before_expiry_event_will_not_happen": True}, "asserted_match")
        with self.assertRaises(ValueError):
            analyze({"event_has_happened": True, "event_has_become_impossible": True}, section="27")


if __name__ == "__main__":
    unittest.main()
