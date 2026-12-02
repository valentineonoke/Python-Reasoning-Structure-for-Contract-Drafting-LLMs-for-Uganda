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
        self.assertEqual(by_id["9(2)"]["status"], "checklist")
        self.assertEqual(by_id["9(3)(a)"]["checklist"], "9(3)")
        self.assertEqual(sections[113]["provision_inventory"]["status"], "unreviewed_partial_inventory")
        late = {x["provision"]: x for x in sections[161]["provision_inventory"]["provisions"]}
        self.assertEqual(late["162(2)(b)"]["status"], "included_in_parent_checklist")
        self.assertEqual(sections[-1]["provision_inventory"]["provisions"][0]["provision"], "Schedule")
        self.assertTrue(all(entry["provision_inventory"]["status"] == "unreviewed_partial_inventory" for entry in sections))
        for number, provision in [(161, "161(c)"), (169, "169(2)")]:
            with self.subTest(number=number):
                items = {item["provision"]: item for item in sections[number - 1]["provision_inventory"]["provisions"]}
                self.assertEqual(items[provision]["status"], "checklist")
        section63 = {x["provision"]: x for x in sections[62]["provision_inventory"]["provisions"]}
        self.assertEqual(section63["63(2)(f)"]["status"], "checklist")
        self.assertEqual(section63["63(2)(a)"]["status"], "included_in_parent_checklist")
        section65 = {x["provision"]: x for x in sections[64]["provision_inventory"]["provisions"]}
        self.assertEqual(section65["65(4)(a)"]["status"], "checklist")
        section53 = {x["provision"]: x for x in sections[52]["provision_inventory"]["provisions"]}
        self.assertEqual(section53["53(2)(a)"]["status"], "checklist")
        self.assertEqual({x["provision"]: x for x in sections[12]["provision_inventory"]["provisions"]}["13(4)"]["status"], "checklist")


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


class PerformanceTests(unittest.TestCase):
    def assert_indicator(self, section, facts, expected):
        report = analyze(facts, section=section)
        self.assertEqual(report["condition_indicator"], expected)
        self.assertIn("not determined", report["summary"])
        self.assertIn("Contracts Act, Cap. 284", report["rule"]["citation"])

    def test_general_performance_respects_exception(self):
        facts = {"party_has_contractual_promise": True}
        self.assert_indicator("32(1)", facts, "unknown")
        self.assert_indicator("32(1)", {**facts, "performance_not_dispensed_with_or_excused": False}, "not_matched")
        self.assert_indicator("32(1)", {**facts, "performance_not_dispensed_with_or_excused": True}, "asserted_match")

    def test_tender_delivery_condition(self):
        facts = {"offer_unconditional": True, "reasonable_opportunity_to_verify_ability_and_willingness": True}
        self.assert_indicator("33(2)", facts, "unknown")
        self.assert_indicator("33(2)", {**facts, "delivery_inspection_condition_satisfied_or_not_applicable": False}, "not_matched")
        self.assert_indicator("33(2)", {**facts, "delivery_inspection_condition_satisfied_or_not_applicable": True}, "asserted_match")

    def test_refusal_option_does_not_override_continuance(self):
        facts = {"party_refuses_or_disables_whole_performance": True}
        self.assert_indicator("34", facts, "unknown")
        self.assert_indicator("34", {**facts, "promisee_has_not_signified_continuance": False}, "not_matched")
        self.assert_indicator("34", {**facts, "promisee_has_not_signified_continuance": True}, "asserted_match")

    def test_joint_liability_and_prior_decree(self):
        self.assert_indicator("38(1)", {"two_or_more_joint_promisors": True}, "unknown")
        self.assert_indicator("38(1)", {"two_or_more_joint_promisors": True, "no_express_agreement_to_contrary": True}, "asserted_match")
        facts = {"promisee_sued_one_or_more_joint_promisors": True, "promisee_obtained_decree": True,
                 "further_suit_same_cause_against_other_joint_promisor": False}
        self.assert_indicator("38(2)", facts, "not_matched")

    def test_representatives_and_joint_promisees(self):
        self.assert_indicator("37(2)", {"joint_promisor_died": True, "joint_promisor_survives": True}, "asserted_match")
        self.assert_indicator("40(2)", {"joint_promisee_died": True, "joint_promisee_survives": None}, "unknown")
        self.assertEqual(analyze({}, section="40(3)")["condition_indicator"], "unknown")

    def test_time_place_remain_assertions(self):
        self.assert_indicator("41(1)", {"performance_without_promisee_request": True, "contract_does_not_specify_time": True}, "asserted_match")
        self.assert_indicator("41(4)", {"performance_without_promisee_request": True}, "unknown")
        self.assertEqual(analyze({}, section="41(6)")["condition_indicator"], "unknown")


class ReciprocalAndRemediesTests(unittest.TestCase):
    def indicator(self, section, **facts):
        report = analyze(facts, section=section)
        self.assertIn("not determined", report["summary"])
        self.assertIn("Cap. 284", report["rule"]["citation"])
        return report["condition_indicator"]

    def test_simultaneous_readiness_or_willingness(self):
        base = {"reciprocal_promises_to_be_performed_simultaneously": True,
                "promisee_not_ready_to_perform": False}
        self.assertEqual(self.indicator("42", **base), "unknown")
        self.assertEqual(self.indicator("42", **base, promisee_not_willing_to_perform=True), "asserted_match")
        self.assertEqual(self.indicator("42", **base, promisee_not_willing_to_perform=False), "not_matched")

    def test_late_performance_notice_not_inferred(self):
        base = {"contract_voidable_for_failure_at_agreed_time": True,
                "promisee_accepted_performance_at_other_time": True}
        self.assertEqual(self.indicator("46(3)", **base), "unknown")
        self.assertEqual(self.indicator("46(3)", **base, no_notice_of_intention_to_claim_when_accepting=False), "not_matched")
        self.assertEqual(self.indicator("46(4)", **base, notice_of_intention_to_claim_given_at_acceptance=True), "asserted_match")

    def test_non_gratuitous_benefit_exception(self):
        base = {"person_lawfully_did_or_delivered_thing_for_another": True,
                "not_intended_gratuitously": True, "other_person_enjoyed_benefit": True}
        self.assertEqual(self.indicator("57(1)", **base), "asserted_match")
        self.assertEqual(self.indicator("57(1)", **{**base, "other_person_enjoyed_benefit": False}), "not_matched")
        self.assertEqual(self.indicator("57(2)"), "unknown")
        self.assertEqual(self.indicator("57(2)", person_sought_to_be_charged_had_no_opportunity_to_accept_or_reject=True), "asserted_match")
        self.assertIn("does not expressly mention restoration", analyze({}, section="57(1)")["rule"]["limitations"])

    def test_third_party_benefit_branch_requires_construction(self):
        base = {"person_is_not_party_to_contract": True, "term_confers_benefit_on_person": True,
                "contract_expressly_allows_person_to_enforce_term": False}
        self.assertEqual(self.indicator("64(1)", **base), "unknown")
        self.assertEqual(self.indicator("64(1)", **base, proper_construction_does_not_show_no_intent_to_enforce=False), "not_matched")
        self.assertEqual(self.indicator("64(1)", **base, proper_construction_does_not_show_no_intent_to_enforce=True), "asserted_match")

    def test_court_discretion_and_insurance_not_inferred(self):
        base = {"sum_paid_or_payable_under_65_2": True,
                "recipient_incurred_pre_discharge_performance_expenses": True}
        self.assertEqual(self.indicator("65(3)", **base), "unknown")
        self.assertEqual(self.indicator("65(3)", **base, court_considers_retention_or_recovery_just=True), "asserted_match")
        insurance = {"court_considering_recovery_or_retention_under_65": True,
                     "insurance_sum_payable_by_reason_of_frustration": True}
        self.assertEqual(self.indicator("65(6)", **insurance), "unknown")
        self.assertEqual(self.indicator("65(6)", **insurance, no_insurance_obligation_under_express_term_or_law=False), "not_matched")

    def test_all_new_conditions_reference_declared_facts(self):
        from contract_reasoner.reciprocal import RULES as reciprocal
        from contract_reasoner.remedies import RULES as remedies

        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))

        for section, model in {**reciprocal, **remedies}.items():
            with self.subTest(section=section):
                all_leaves = leaves(model["condition"]) | set().union(*(leaves(branch["condition"]) for branch in model.get("branches", [])))
                self.assertEqual(all_leaves, set(model["elements"]))
                self.assertEqual(analyze({}, section=section)["condition_indicator"], "unknown")
                true_facts = {key: True for key in model["elements"]}
                for pair in model.get("conflicts", []):
                    true_facts[pair[1]] = False
                self.assertEqual(analyze(true_facts, section=section)["condition_indicator"], "asserted_match")
                self.assertEqual(analyze({key: False for key in model["elements"]}, section=section)["condition_indicator"], "not_matched")


class GuaranteeTests(unittest.TestCase):
    def indicator(self, section, **facts):
        result = analyze(facts, section=section)
        self.assertIn("not determined", result["summary"])
        self.assertIn("Cap. 284", result["rule"]["citation"])
        return result["condition_indicator"]

    def test_section_67_definitions_are_scoped_and_cited(self):
        from contract_reasoner.statute import DEFINITIONS_PART_VIII_2023
        expected = {"creditor", "continuing guarantee", "contract of guarantee", "contract of indemnity",
                    "guarantor", "indemnity", "principal debtor"}
        self.assertEqual(set(DEFINITIONS_PART_VIII_2023), expected)
        for term, item in DEFINITIONS_PART_VIII_2023.items():
            with self.subTest(term=term):
                self.assertEqual(item["section"], "67")
                self.assertIn("Part VIII", item["scope"])
                self.assertEqual(item["review_status"], "unreviewed_paraphrase")
                self.assertIn("Cap. 284", item["citation"])
        self.assertIn("oral or written", DEFINITIONS_PART_VIII_2023["contract of guarantee"]["description"])
        self.assertIn("9(6)", DEFINITIONS_PART_VIII_2023["contract of guarantee"]["limitations"])
        self.assertEqual(set(section_index()[66]["definition_terms"]), expected)
        self.assertEqual(section_index()[66]["coverage"], "definitions_partially_formalized")
        self.assertEqual(analyze({}, section="70(1)")["definitions"]["guarantor"]["section"], "67")

    def test_indemnity_authorisation_alternative_and_text_warning(self):
        base = {"promisee_under_contract_of_indemnity": True, "promisee_acted_within_authority": True,
                "promisor_may_be_compelled_to_pay_suit_costs": True,
                "promisor_authorised_bringing_or_defending_suit": False}
        self.assertEqual(self.indicator("68(b)", **base), "unknown")
        self.assertEqual(self.indicator("68(b)", **base,
                         promisee_did_not_contravene_promisor_orders_in_suit=True,
                         promisee_acted_prudently_without_indemnity=True), "asserted_match")
        self.assertEqual(self.indicator("68(b)", **{**base, "promisor_authorised_bringing_or_defending_suit": True}), "asserted_match")
        self.assertIn("promisor", analyze({}, section="68(a)")["rule"]["limitations"])
        self.assertIn("interpretation", analyze({}, section="68(c)")["rule"]["limitations"])

    def test_death_revocation_contrary_contract_and_timing(self):
        base = {"continuing_guarantee": True, "guarantor_died": True,
                "transaction_is_future_to_death": True}
        self.assertEqual(self.indicator("71(2)", **base), "unknown")
        self.assertEqual(self.indicator("71(2)", **base, no_contract_to_contrary=False), "not_matched")
        self.assertEqual(self.indicator("71(2)", **base, no_contract_to_contrary=True), "asserted_match")
        self.assertEqual(self.indicator("71(2)", **{**base, "transaction_is_future_to_death": False}, no_contract_to_contrary=True), "not_matched")

    def test_discharge_exceptions_and_causation(self):
        facts = {"creditor_and_principal_debtor_contract": True, "creditor_compromises_with_debtor": True}
        self.assertEqual(self.indicator("75", **facts), "unknown")
        self.assertEqual(self.indicator("75", **facts, guarantor_did_not_assent_to_contract=False), "not_matched")
        self.assertEqual(self.indicator("75", **facts, guarantor_did_not_assent_to_contract=True), "asserted_match")
        impairment = {"guarantor_eventual_remedy_against_debtor_impaired": True,
                      "creditor_acted_inconsistently_with_guarantor_right": True}
        self.assertEqual(self.indicator("79", **impairment), "unknown")
        self.assertEqual(self.indicator("79", **impairment, impairment_due_to_creditor_act_or_omission=False), "not_matched")
        self.assertEqual(self.indicator("79", **impairment, impairment_due_to_creditor_act_or_omission=True), "asserted_match")

    def test_guarantor_security_consent_and_subrogation(self):
        security = {"security_under_81_1": True, "creditor_lost_or_parted_with_security": True}
        self.assertEqual(self.indicator("81(2)", **security), "unknown")
        self.assertEqual(self.indicator("81(2)", **security, guarantor_did_not_consent=False), "not_matched")
        self.assertEqual(self.indicator("81(2)", **security, guarantor_did_not_consent=True), "asserted_match")
        self.assertEqual(self.indicator("80", guaranteed_debt_became_due=True), "unknown")
        self.assertEqual(self.indicator("80", guaranteed_debt_became_due=True,
                         guarantor_paid_or_performed_all_guarantor_is_liable_for=True), "asserted_match")

    def test_misrepresentation_creditor_knowledge_and_assent(self):
        facts = {"guarantee_obtained_by_misrepresentation": True,
                 "misrepresentation_concerns_material_part_of_transaction": True,
                 "misrepresentation_made_by_creditor": False}
        self.assertEqual(self.indicator("82", **facts), "unknown")
        self.assertEqual(self.indicator("82", **facts, misrepresentation_with_creditor_knowledge_and_assent=True), "asserted_match")
        self.assertEqual(self.indicator("82", **facts, misrepresentation_with_creditor_knowledge_and_assent=False), "not_matched")

    def test_all_guarantee_rules_registered_and_use_declared_facts(self):
        from contract_reasoner.guarantee import RULES
        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))
        for section, model in RULES.items():
            with self.subTest(section=section):
                self.assertIn(section, available_rules())
                self.assertEqual(leaves(model["condition"]), set(model["elements"]))
                self.assertEqual(self.indicator(section), "unknown")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], True)), "asserted_match")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], False)), "not_matched")
                self.assertIn(section, section_index()[int(section.split("(")[0]) - 1]["formalized_subsections"])
        section68 = {x["provision"]: x for x in section_index()[67]["provision_inventory"]["provisions"]}
        self.assertEqual(section68["68(a)"]["status"], "checklist")
        section79 = {x["provision"]: x for x in section_index()[78]["provision_inventory"]["provisions"]}
        self.assertEqual(section79["79(a)"]["status"], "included_in_parent_checklist")


class BailmentTests(unittest.TestCase):
    def indicator(self, section, **facts):
        result = analyze(facts, section=section)
        self.assertIn("not determined", result["summary"])
        self.assertIn("Contracts Act, Cap. 284", result["rule"]["citation"])
        return result["condition_indicator"]

    def test_definitions_are_part_nine_scoped_and_cited(self):
        from contract_reasoner.statute import DEFINITIONS_PART_IX_2023
        expected = {"bailee", "bailment", "bailor", "pledge", "pledgee", "pledgor"}
        self.assertEqual(set(DEFINITIONS_PART_IX_2023), expected)
        for term, definition in DEFINITIONS_PART_IX_2023.items():
            with self.subTest(term=term):
                self.assertEqual(definition["section"], "87")
                self.assertIn("Part IX", definition["scope"])
                self.assertIn("Cap. 284", definition["citation"])
                self.assertEqual(definition["review_status"], "unreviewed_paraphrase")
        self.assertIn("purpose", DEFINITIONS_PART_IX_2023["bailment"]["description"])
        self.assertEqual(set(section_index()[86]["definition_terms"]), expected)
        self.assertEqual(section_index()[86]["coverage"], "definitions_partially_formalized")
        self.assertEqual(analyze({}, section="91")["definitions"]["bailee"]["section"], "87")
        self.assertNotIn("bailee", analyze({}, version_date="2010-05-28")["definitions"])

    def test_disclosure_fault_and_hire_distinction(self):
        facts = {"fault_in_bailed_goods": True, "bailor_aware_of_fault": True,
                 "fault_materially_interferes_with_use": False}
        self.assertEqual(self.indicator("90(1)", **facts), "unknown")
        self.assertEqual(self.indicator("90(1)", **facts, fault_exposes_bailee_to_extraordinary_risk=True), "asserted_match")
        self.assertEqual(self.indicator("90(1)", **facts, fault_exposes_bailee_to_extraordinary_risk=False), "not_matched")
        hire = {"goods_bailed_for_hire": True, "damage_from_fault_in_bailed_goods": True}
        self.assertEqual(self.indicator("90(3)", **hire), "asserted_match")
        self.assertIn("whether or not", analyze(hire, section="90(3)")["rule"]["possible_consequence"])
        self.assertEqual(self.indicator("90(2)", disclosure_required_under_90_1=True,
                         bailor_did_not_make_required_disclosure=True), "unknown")

    def test_care_defense_requires_absence_of_special_contract(self):
        facts = {"loss_destruction_or_deterioration_of_bailed_goods": True,
                 "bailee_took_care_required_by_91": True}
        self.assertEqual(self.indicator("92", **facts), "unknown")
        self.assertEqual(self.indicator("92", **facts, no_special_contract=False), "not_matched")
        self.assertEqual(self.indicator("92", **facts, no_special_contract=True), "asserted_match")

    def test_mixtures_consent_and_separability(self):
        base = {"bailee_mixed_bailor_goods_with_own_goods": True, "mixture_without_bailor_consent": True}
        self.assertEqual(self.indicator("95(2)", **base), "unknown")
        self.assertEqual(self.indicator("95(2)", **base, goods_in_mixture_can_be_separated_or_divided=True), "asserted_match")
        self.assertEqual(self.indicator("95(2)", **base, goods_in_mixture_can_be_separated_or_divided=False), "not_matched")
        self.assertEqual(self.indicator("95(4)", **base, cannot_separate_bailed_goods_and_deliver_them_back=True), "asserted_match")
        self.assertEqual(self.indicator("95(3)", mixture_under_95_2=True), "asserted_match")
        self.assertEqual(self.indicator("95(3)", mixture_under_95_2=True, damage_arose_from_mixture=True), "asserted_match")

    def test_termination_alternatives_do_not_imply_gratuitous(self):
        self.assertEqual(self.indicator("99", bailor_or_bailee_died=True), "unknown")
        self.assertEqual(self.indicator("99", bailor_or_bailee_died=True, gratuitous_bailment=False), "not_matched")
        self.assertEqual(self.indicator("99", bailor_or_bailee_died=True, gratuitous_bailment=True), "asserted_match")
        self.assertEqual(self.indicator("97", goods_bailed_to_bailee=True, bailment_time_expired=False), "unknown")
        self.assertEqual(self.indicator("97", goods_bailed_to_bailee=True, bailment_time_expired=False, bailment_purpose_expired=True), "asserted_match")

    def test_good_faith_and_contrary_agreement_not_inferred(self):
        facts = {"bailor_has_no_title_to_goods": True,
                 "bailee_delivered_goods_back_to_bailor_or_per_directions": True}
        self.assertEqual(self.indicator("103", **facts), "unknown")
        self.assertEqual(self.indicator("103", **facts, bailee_acted_in_good_faith=False), "not_matched")
        self.assertEqual(self.indicator("103", **facts, bailee_acted_in_good_faith=True), "asserted_match")
        self.assertEqual(self.indicator("102", several_joint_owners_bailed_goods=True), "unknown")
        self.assertEqual(self.indicator("102", several_joint_owners_bailed_goods=True, no_agreement_to_contrary=False), "not_matched")

    def test_finder_compensation_reward_and_sale_threshold(self):
        self.assertEqual(self.indicator("105(2)", owner_offered_specific_reward_for_return_of_lost_goods=True), "unknown")
        self.assertEqual(self.indicator("105(2)", owner_offered_specific_reward_for_return_of_lost_goods=True,
                         finder_has_not_received_compensation=False), "not_matched")
        self.assertIn("compensation", analyze({}, section="105(2)")["rule"]["limitations"])
        base = {"goods_found_are_commonly_subject_of_sale": True,
                "owner_cannot_be_found_with_reasonable_diligence": False,
                "owner_refused_lawful_charges_upon_demand": True,
                "goods_in_danger_of_perishing": False,
                "goods_in_danger_of_losing_greater_part_of_value": False}
        self.assertEqual(self.indicator("106", **base), "unknown")
        self.assertEqual(self.indicator("106", **base, lawful_finder_charges_amount_to_two_thirds_of_value=True), "asserted_match")
        self.assertEqual(self.indicator("106", **base, lawful_finder_charges_amount_to_two_thirds_of_value=False), "not_matched")

    def test_all_bailment_rules_registered_with_declared_facts(self):
        from contract_reasoner.bailment import RULES
        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))
        for section, model in RULES.items():
            with self.subTest(section=section):
                self.assertIn(section, available_rules())
                all_leaves = leaves(model["condition"]) | set().union(*(leaves(branch["condition"]) for branch in model.get("branches", [])))
                self.assertEqual(all_leaves, set(model["elements"]))
                self.assertEqual(self.indicator(section), "unknown")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], True)), "asserted_match")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], False)), "not_matched")
                self.assertIn(section, section_index()[int(section.split("(")[0]) - 1]["formalized_subsections"])
        for number, provision in [(99, "99(e)"), (106, "106(b)")]:
            items = {x["provision"]: x for x in section_index()[number - 1]["provision_inventory"]["provisions"]}
            self.assertEqual(items[provision]["status"], "included_in_parent_checklist")


class PledgeTests(unittest.TestCase):
    def indicator(self, section, **facts):
        result = analyze(facts, section=section)
        self.assertIn("not determined", result["summary"])
        self.assertIn("Contracts Act, Cap. 284", result["rule"]["citation"])
        return result["condition_indicator"]

    def test_bailee_lien_requires_absence_of_contrary_contract(self):
        facts = {"goods_bailed_to_bailee": True,
                 "bailee_rendered_service_involving_labour_or_skill_on_goods": True,
                 "service_in_accordance_with_purpose_of_bailment": True,
                 "remuneration_due_for_service_not_received": True}
        self.assertEqual(self.indicator("107", **facts), "unknown")
        self.assertEqual(self.indicator("107", **facts, no_contract_to_contrary=False), "not_matched")
        self.assertEqual(self.indicator("107", **facts, no_contract_to_contrary=True), "asserted_match")

    def test_general_lien_and_express_contract(self):
        facts = {"person_not_in_class_mentioned_in_108_1": True, "goods_bailed_to_person": True,
                 "retention_as_security_for_balance_due": True}
        self.assertEqual(self.indicator("108(2)", **facts), "unknown")
        self.assertEqual(self.indicator("108(2)", **facts, no_express_contract_for_retention=False), "not_matched")
        self.assertEqual(self.indicator("108(2)", **facts, no_express_contract_for_retention=True), "asserted_match")

    def test_presumption_for_subsequent_advances_is_not_assumed(self):
        facts = {"goods_pledged_to_pledgee": True, "retention_not_for_purpose_of_pledge": True}
        self.assertEqual(self.indicator("110(1)", **facts), "unknown")
        self.assertEqual(self.indicator("110(1)", **facts, no_contract_to_allow_that_retention=False), "not_matched")
        self.assertEqual(self.indicator("110(2)", pledgee_made_subsequent_advances=True), "unknown")
        self.assertEqual(self.indicator("110(2)", pledgee_made_subsequent_advances=True, nothing_to_contrary=True), "asserted_match")
        self.assertEqual(self.indicator("110(1)", **facts), "unknown")

    def test_source_negative_expenses_and_shortfall_not_reversed(self):
        expense = analyze({"pledgee_incurred_extraordinary_expenses_for_preservation": True}, section="111")
        self.assertIn("not entitled", expense["rule"]["possible_consequence"])
        self.assertIn("not corrected", expense["rule"]["limitations"])
        facts = {"sale_undertaken_in_accordance_with_112_1_b": True}
        self.assertEqual(self.indicator("112(2)", **facts), "unknown")
        self.assertEqual(self.indicator("112(2)", **facts, proceeds_less_than_amount_due=True), "asserted_match")
        self.assertEqual(self.indicator("112(2)", **facts, proceeds_greater_than_amount_due=True), "asserted_match")
        result = analyze({**facts, "proceeds_less_than_amount_due": True}, section="112(2)")
        self.assertIn("not liable", result["rule"]["possible_consequence"])
        self.assertIn("surplus", result["rule"]["possible_consequence"])
        with self.assertRaises(ValueError):
            analyze({**facts, "proceeds_less_than_amount_due": True, "proceeds_greater_than_amount_due": True}, section="112(2)")

    def test_sale_notice_and_redemption_before_actual_sale(self):
        sale = {"pledged_goods_secure_debt_or_promise": True, "pledgor_defaulted_at_stipulated_time": True}
        self.assertEqual(self.indicator("112(1)(b)", **sale), "unknown")
        self.assertEqual(self.indicator("112(1)(b)", **sale, pledgee_gave_pledgor_reasonable_notice_of_sale=False), "not_matched")
        self.assertEqual(self.indicator("112(1)(b)", **sale, pledgee_gave_pledgor_reasonable_notice_of_sale=True), "asserted_match")
        redemption = {"time_stipulated_for_pledged_debt_or_promise": True, "pledgor_defaulted_at_stipulated_time": True,
                      "redemption_is_after_default": True}
        self.assertEqual(self.indicator("113(1)", **redemption), "unknown")
        self.assertEqual(self.indicator("113(1)", **redemption, actual_sale_has_not_occurred=False), "not_matched")
        self.assertEqual(self.indicator("113(1)", **redemption, actual_sale_has_not_occurred=True), "asserted_match")
        self.assertEqual(self.indicator("113(2)", goods_redeemed_under_113_1=True), "unknown")

    def test_mercantile_agent_deeming_and_unrescinded_contract_are_distinct(self):
        self.assertEqual(self.indicator("114(1)", person_is_mercantile_agent=True), "unknown")
        result = analyze({"pledge_made_under_114_1": True}, section="114(2)")
        self.assertEqual(result["condition_indicator"], "asserted_match")
        self.assertIn("shall be taken", result["rule"]["possible_consequence"])
        self.assertNotIn("pledgee_acted_in_good_faith", result["rule"]["elements"])
        facts = {"pledgor_obtained_possession_of_pledged_goods_under_contract_voidable_under_15_1": True,
                 "contract_not_rescinded_at_time_of_pledge": True, "pledgee_acted_in_good_faith": True}
        self.assertEqual(self.indicator("114(4)", **facts), "unknown")
        self.assertEqual(self.indicator("114(4)", **facts, pledgee_without_notice_of_defect_in_pledgor_title=False), "not_matched")
        self.assertEqual(self.indicator("114(4)", **facts, pledgee_without_notice_of_defect_in_pledgor_title=True), "unknown")
        self.assertEqual(self.indicator("114(4)", **facts, pledgee_without_notice_of_defect_in_pledgor_title=True,
                         statutory_other_goods_reference_applies=True), "asserted_match")
        self.assertIn("other goods", analyze({}, section="114(4)")["rule"]["limitations"])

    def test_all_pledge_rules_registered_and_condition_inputs_declared(self):
        from contract_reasoner.pledge import RULES
        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))
        for section, model in RULES.items():
            with self.subTest(section=section):
                self.assertIn(section, available_rules())
                self.assertEqual(leaves(model["condition"]), set(model["elements"]))
                self.assertEqual(self.indicator(section), "unknown")
                if section != "112(2)":
                    self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], True)), "asserted_match")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], False)), "not_matched")
                self.assertIn(section, section_index()[int(section.split("(")[0]) - 1]["formalized_subsections"])
        for number, provision in [(109, "109(c)"), (112, "112(1)(b)"), (114, "114(4)")]:
            items = {x["provision"]: x for x in section_index()[number - 1]["provision_inventory"]["provisions"]}
            self.assertEqual(items[provision]["status"], "checklist")


class AgencyTests(unittest.TestCase):
    def indicator(self, section, **facts):
        report = analyze(facts, section=section)
        self.assertIn("not determined", report["summary"])
        self.assertIn("Contracts Act, Cap. 284", report["rule"]["citation"])
        return report["condition_indicator"]

    def test_part_x_definitions_are_scoped_versioned_and_discoverable(self):
        import json
        import subprocess
        import sys
        from contract_reasoner.statute import DEFINITIONS_PART_X_2023
        expected = {"agent", "principal", "sub-agent"}
        self.assertEqual(set(DEFINITIONS_PART_X_2023), expected)
        for term, definition in DEFINITIONS_PART_X_2023.items():
            with self.subTest(term=term):
                self.assertEqual(definition["section"], "117")
                self.assertEqual(definition["review_status"], "unreviewed_paraphrase")
                self.assertIn("Part X", definition["scope"])
                self.assertIn("Cap. 284", definition["citation"])
        self.assertEqual(section_index()[116]["coverage"], "definitions_partially_formalized")
        self.assertEqual(set(section_index()[116]["definition_terms"]), expected)
        self.assertEqual(analyze({}, section="118")["definitions"]["sub-agent"]["section"], "117")
        self.assertNotIn("sub-agent", analyze({}, version_date="2010-05-28")["definitions"])
        output = subprocess.check_output([sys.executable, "-m", "contract_reasoner", "definitions", "--term", "agent"], text=True)
        self.assertEqual(json.loads(output)["definitions"]["agent"]["section"], "117")

    def test_capacity_qualified_by_each_element(self):
        for section, key in [("118", "not_disqualified_by_applicable_law_from_appointing_agent"),
                             ("119", "not_disqualified_by_applicable_law_from_acting_as_agent")]:
            with self.subTest(section=section):
                base = {"person_at_least_18": True, "person_of_sound_mind": True}
                self.assertEqual(self.indicator(section, **base), "unknown")
                self.assertEqual(self.indicator(section, **base, **{key: False}), "not_matched")
                self.assertEqual(self.indicator(section, **base, **{key: True}), "asserted_match")

    def test_authority_can_be_express_or_implied_without_factual_inference(self):
        self.assertEqual(self.indicator("121(2)", authority_given_by_spoken_or_written_words=False), "unknown")
        self.assertEqual(self.indicator("121(2)", authority_given_by_spoken_or_written_words=False,
                         authority_to_be_inferred_from_circumstances=True), "asserted_match")
        base = {"agent_authorised_to_do_act": True, "additional_thing_necessary_to_do_act": True}
        self.assertEqual(self.indicator("122(1)", **base), "unknown")
        self.assertEqual(self.indicator("122(1)", **base, additional_thing_is_lawful=False), "not_matched")
        self.assertEqual(self.indicator("122(1)", **base, additional_thing_is_lawful=True), "asserted_match")

    def test_personal_act_exception_not_inferred_and_125_4_flagged(self):
        base = {"agent_expressly_or_impliedly_undertook_act_personally": True,
                "agent_employs_another_to_perform_act": True}
        self.assertEqual(self.indicator("124(1)", **base), "unknown")
        self.assertEqual(self.indicator("124(1)", **base, no_exception_under_124_2_or_124_3=False), "not_matched")
        self.assertEqual(self.indicator("124(1)", **base, no_exception_under_124_2_or_124_3=True), "asserted_match")
        self.assertEqual(self.indicator("124(2)", agent_expressly_or_impliedly_undertook_act_personally=True), "unknown")
        self.assertEqual(self.indicator("124(3)", agent_expressly_or_impliedly_undertook_act_personally=True,
                         nature_of_agency_allows_subagent=True), "asserted_match")
        self.assertIn("125(4)", analyze({}, section="124(2)")["rule"]["limitations"])
        self.assertIn("124", analyze({}, section="125(4)")["rule"]["limitations"])
        self.assertEqual(self.indicator("125(3)", subagent_acts_in_question=True), "asserted_match")
        self.assertEqual(self.indicator("125(3)", subagent_acts_in_question=True, no_fraud_or_wilful_wrongdoing=False), "asserted_match")

    def test_ratification_knowledge_and_third_party_rights(self):
        self.assertEqual(self.indicator("129(1)", act_done_by_person_on_behalf_of_another=True,
                         act_done_without_other_person_knowledge=False), "unknown")
        self.assertEqual(self.indicator("129(1)", act_done_by_person_on_behalf_of_another=True,
                         act_done_without_other_person_authority=True), "asserted_match")
        self.assertEqual(self.indicator("131", ratification_of_act_in_question=True), "unknown")
        self.assertEqual(self.indicator("131", ratification_of_act_in_question=True,
                         ratifying_person_knowledge_of_case_facts_is_defective=True), "asserted_match")
        base = {"act_done_on_behalf_of_person_without_authority": True, "ratification_of_act_in_question": True,
                "act_if_authorised_would_subject_third_person_to_damages": False}
        self.assertEqual(self.indicator("133", **base), "unknown")
        self.assertEqual(self.indicator("133", **base, act_if_authorised_would_terminate_third_person_right_to_interest=True), "asserted_match")
        self.assertIn("right to interest", analyze({}, section="133")["rule"]["limitations"])

    def test_termination_restriction_and_party_specific_notice(self):
        self.assertEqual(self.indicator("134", agency_exists=True, principal_or_agent_dies=True), "asserted_match")
        facts = {"agent_has_interest_in_property_subject_of_agency": True, "termination_would_prejudice_that_interest": True}
        self.assertEqual(self.indicator("135", **facts), "unknown")
        self.assertEqual(self.indicator("135", **facts, no_express_contract_within_section_135=False), "not_matched")
        self.assertEqual(self.indicator("135", **facts, no_express_contract_within_section_135=True), "asserted_match")
        revoke = {"principal_gave_agent_authority": True, "authority_not_yet_exercised_to_bind_principal": True}
        self.assertEqual(self.indicator("136", **revoke), "unknown")
        self.assertEqual(self.indicator("136", **revoke, section_135_does_not_bar_revocation=False), "not_matched")
        termination = {"termination_of_agent_authority": True, "termination_not_known_to_agent": False}
        self.assertEqual(self.indicator("141", **termination), "unknown")
        self.assertEqual(self.indicator("141", **termination, termination_not_known_to_third_party=True), "asserted_match")
        self.assertIn("party-specific", analyze({}, section="141")["rule"]["limitations"])

    def test_143_retains_statutory_cross_reference(self):
        result = analyze({"agent_authority_terminated": True}, section="143")
        self.assertEqual(result["condition_indicator"], "unknown")
        self.assertIn("section 146", result["rule"]["possible_consequence"])
        self.assertIn("verification", result["rule"]["limitations"])

    def test_agency_checklist_registration_conditions_and_inventory(self):
        from contract_reasoner.agency import RULES
        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))
        for section, model in RULES.items():
            with self.subTest(section=section):
                self.assertIn(section, available_rules())
                all_leaves = leaves(model["condition"]) | set().union(*(leaves(branch["condition"]) for branch in model.get("branches", [])))
                self.assertEqual(all_leaves, set(model["elements"]))
                self.assertEqual(self.indicator(section), "unknown")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], True)), "asserted_match")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], False)), "not_matched")
                self.assertIn(section, section_index()[int(section.split("(")[0]) - 1]["formalized_subsections"])
        for number, provision in [(118, "118(a)"), (119, "119(c)"), (134, "134(h)"), (142, "142(b)")]:
            items = {x["provision"]: x for x in section_index()[number - 1]["provision_inventory"]["provisions"]}
            self.assertEqual(items[provision]["status"], "included_in_parent_checklist")
        for number, provision in [(121, "121(3)"), (125, "125(4)")]:
            items = {x["provision"]: x for x in section_index()[number - 1]["provision_inventory"]["provisions"]}
            self.assertEqual(items[provision]["status"], "checklist")


class AgencyDutiesTests(unittest.TestCase):
    def indicator(self, section, **facts):
        report = analyze(facts, section=section)
        self.assertIn("not determined", report["summary"])
        self.assertIn("Contracts Act, Cap. 284", report["rule"]["citation"])
        return report["condition_indicator"]

    def test_144_directions_or_custom_and_loss_or_profit(self):
        base = {"agent_acted_contrary_to_144_1": True, "loss_suffered": False}
        self.assertEqual(self.indicator("144(2)", **base), "unknown")
        self.assertEqual(self.indicator("144(2)", **base, profit_accrued=True), "asserted_match")
        self.assertEqual(self.indicator("144(2)", **base, profit_accrued=False), "not_matched")
        rule = analyze({}, section="144(1)")["rule"]
        self.assertIn("if there are no directions", rule["possible_consequence"])

    def test_148_consent_disclosure_and_alternative_extra_element(self):
        base = {"agent_dealt_on_own_account_in_agency_business": True,
                "agent_did_not_obtain_principal_consent": True}
        self.assertEqual(self.indicator("148", **base, agent_dishonestly_concealed_material_fact=True), "unknown")
        base["agent_did_not_acquaint_principal_with_all_known_material_circumstances"] = True
        self.assertEqual(self.indicator("148", **base, agent_dealing_unfavourable_to_principal=True), "asserted_match")
        self.assertEqual(self.indicator("148", **base, agent_dealing_unfavourable_to_principal=False,
                         agent_dishonestly_concealed_material_fact=False), "not_matched")

    def test_retention_and_indemnity_require_exceptions_and_good_faith(self):
        self.assertEqual(self.indicator("152", agent_act_not_completed=True), "unknown")
        self.assertEqual(self.indicator("152", agent_act_not_completed=True, no_special_contract=False), "not_matched")
        self.assertEqual(self.indicator("152", agent_act_not_completed=True, no_special_contract=True), "asserted_match")
        self.assertEqual(self.indicator("155(2)", principal_employed_agent_to_do_act=True), "unknown")
        self.assertEqual(self.indicator("155(2)", principal_employed_agent_to_do_act=True, agent_did_act_in_good_faith=False), "not_matched")
        self.assertEqual(self.indicator("155(2)", principal_employed_agent_to_do_act=True, agent_did_act_in_good_faith=True), "asserted_match")
        self.assertIn("criminal", analyze({}, section="156")["rule"]["possible_consequence"] if "criminal" in analyze({}, section="156")["rule"]["possible_consequence"] else analyze({}, section="156")["rule"]["elements"]["principal_employed_agent_to_do_criminal_act"])

    def test_159_separability_and_source_parties(self):
        base = {"agent_did_more_than_authorised": True}
        self.assertEqual(self.indicator("159(1)", **base), "unknown")
        self.assertEqual(self.indicator("159(1)", **base, authorised_part_can_be_separated_from_unauthorised_part=True), "asserted_match")
        self.assertEqual(self.indicator("159(2)", **base, unauthorised_part_cannot_be_separated_from_authorised_part=True), "asserted_match")
        self.assertIn("between agent and principal", analyze({}, section="159(1)")["rule"]["possible_consequence"])
        self.assertIn("third-party", analyze({}, section="159(1)")["rule"]["limitations"])

    def test_161_exception_is_not_assumed_absent(self):
        base = {"agent_entered_contract_on_behalf_of_principal": True, "no_contract_to_contrary": True}
        self.assertEqual(self.indicator("161", **base), "unknown")
        self.assertEqual(self.indicator("161", **base, no_statutory_exception_under_161_a_b_or_c=False), "not_matched")
        self.assertEqual(self.indicator("161", **base, no_statutory_exception_under_161_a_b_or_c=True), "asserted_match")
        self.assertEqual(self.indicator("161(c)", agent_entered_contract_on_behalf_of_principal=True,
                         principal_name_disclosed=True), "unknown")
        self.assertEqual(self.indicator("161(c)", agent_entered_contract_on_behalf_of_principal=True,
                         principal_name_disclosed=True, principal_cannot_be_sued=True), "asserted_match")

    def test_162_vs_163_knowledge_wording_and_disclosure_alternatives(self):
        self.assertEqual(self.indicator("162(1)", agent_entered_contract_with_person=True,
                         person_does_not_know_other_is_agent=True), "asserted_match")
        self.assertEqual(self.indicator("163", person_contracts_with_other_who_is_agent=True,
                         person_lacked_knowledge_other_is_agent=True, principal_requires_contract_performance=True), "unknown")
        base = {"principal_disclosed_self_before_contract_completed": True,
                "other_party_can_show_would_not_contract_if_principal_identity_known": False}
        self.assertEqual(self.indicator("162(2)", **base), "unknown")
        self.assertEqual(self.indicator("162(2)", **base, other_party_can_show_would_not_contract_if_agency_known=True), "asserted_match")
        self.assertEqual(self.indicator("162(2)", **base, other_party_can_show_would_not_contract_if_agency_known=False), "not_matched")

    def test_fraud_and_induced_belief_do_not_assume_ratification(self):
        facts = {"person_fraudulently_represented_authorised_agency": True,
                 "representation_induced_third_person_to_deal_as_agent": True,
                 "third_person_incurred_loss_or_damage": True}
        self.assertEqual(self.indicator("166", **facts), "unknown")
        self.assertEqual(self.indicator("166", **facts, alleged_principal_did_not_ratify_acts=False), "not_matched")
        self.assertEqual(self.indicator("166", **facts, alleged_principal_did_not_ratify_acts=True), "asserted_match")
        self.assertEqual(self.indicator("168", agent_without_authority_acted_or_incurred_obligation_to_third_person_for_principal=True), "unknown")

    def test_169_source_wording_and_170_require_cabinet_approval(self):
        result = analyze({}, section="169(2)")
        self.assertIn("authority of a principal", result["rule"]["limitations"])
        facts = {"minister_proposes_schedule_amendment": True, "amendment_by_statutory_instrument": True}
        self.assertEqual(self.indicator("170", **facts), "unknown")
        self.assertEqual(self.indicator("170", **facts, cabinet_approval_given=False), "not_matched")
        self.assertEqual(self.indicator("170", **facts, cabinet_approval_given=True), "asserted_match")
        self.assertIn("not establish", analyze(facts, section="170")["rule"]["limitations"])

    def test_all_later_agency_rules_registered_cited_and_inventory_partial(self):
        from contract_reasoner.agency_duties import RULES
        def leaves(condition):
            if isinstance(condition, str):
                return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))
        for section, model in RULES.items():
            with self.subTest(section=section):
                self.assertIn(section, available_rules())
                referenced = leaves(model["condition"])
                for branch in model.get("branches", []):
                    referenced |= leaves(branch["condition"])
                self.assertEqual(referenced, set(model["elements"]))
                self.assertEqual(self.indicator(section), "unknown")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], True)), "asserted_match")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], False)), "not_matched")
                self.assertIn(section, section_index()[int(section.split("(")[0]) - 1]["formalized_subsections"])
        items = {x["provision"]: x for x in section_index()[161]["provision_inventory"]["provisions"]}
        self.assertEqual(items["162(2)(a)"]["status"], "included_in_parent_checklist")
        self.assertEqual(section_index()[169]["coverage"], "partial_formalization")
        self.assertEqual(section_index()[-1]["coverage"], "value_paraphrased_only")


class IndexedGapTests(unittest.TestCase):
    def indicator(self, section, **facts):
        report = analyze(facts, section=section)
        self.assertIn("not determined", report["summary"])
        self.assertIn("Contracts Act, Cap. 284", report["rule"]["citation"])
        return report["condition_indicator"]

    def test_context_checks_do_not_establish_formation_or_override_other_law(self):
        self.assertEqual(self.indicator("8(1)"), "unknown")
        self.assertEqual(self.indicator("8(1)", promise_in_question=True), "asserted_match")
        self.assertIn("No promise", analyze({}, section="8(1)")["rule"]["limitations"])
        self.assertIn("9(5)", analyze({}, section="9(2)")["rule"]["limitations"])
        self.assertIn("Part VIII", analyze({}, section="9(7)")["rule"]["possible_consequence"])
        self.assertIn("edition", analyze({}, section="13(4)")["rule"]["limitations"])

    def test_performance_by_promisor_and_competent_person_not_conflated(self):
        base = {"case_shows_intention_promise_to_be_performed_by_promisor": True}
        self.assertEqual(self.indicator("35(a)", **base), "asserted_match")
        self.assertEqual(self.indicator("35(b)", **base), "unknown")
        self.assertEqual(self.indicator("35(b)", **base, competent_person_employed_by_promisor_or_representative=False), "not_matched")
        self.assertEqual(self.indicator("35(b)", **base, competent_person_employed_by_promisor_or_representative=True), "asserted_match")
        self.assertIn("relationship", analyze({}, section="35(b)")["rule"]["limitations"])

    def test_joint_release_effects_and_2023_source_wording(self):
        facts = {"two_or_more_persons_made_joint_promise": True, "promisee_released_one_joint_promisor": True}
        self.assertEqual(self.indicator("39(a)", **facts), "asserted_match")
        self.assertEqual(self.indicator("39(b)", **facts), "asserted_match")
        model = analyze({}, section="40(3)")["rule"]
        self.assertIn("persons who make a joint promise", model["limitations"])
        self.assertIn("37(3)", model["limitations"])
        self.assertEqual(self.indicator("40(3)", persons_who_made_joint_promise_died=True), "asserted_match")

    def test_void_contract_court_discretion_and_cap_are_not_guessed(self):
        base = {"expenses_incurred_for_contract_performance": True,
                "contract_became_void_after_performance_under_24_2": True}
        self.assertEqual(self.indicator("53(2)(b)", **base), "unknown")
        self.assertEqual(self.indicator("53(2)(b)", **base, court_considers_order_just_in_all_circumstances=False), "not_matched")
        self.assertEqual(self.indicator("53(2)(b)", **base, court_considers_order_just_in_all_circumstances=True), "asserted_match")
        c = {**base, "court_considers_order_just_in_all_circumstances": True}
        self.assertEqual(self.indicator("53(2)(c)", **c), "unknown")
        self.assertEqual(self.indicator("53(2)(c)", **c, recovery_not_greater_in_value_than_expenses_incurred=False), "not_matched")
        self.assertEqual(self.indicator("53(2)(c)", **c, recovery_not_greater_in_value_than_expenses_incurred=True), "asserted_match")

    def test_nonfundamental_breach_requires_compensation_review(self):
        self.assertEqual(self.indicator("63(2)(f)", claimant_committed_fundamental_breach=False), "unknown")
        self.assertEqual(self.indicator("63(2)(f)", claimant_committed_nonfundamental_breach=True), "asserted_match")
        report = analyze({"claimant_committed_nonfundamental_breach": True}, section="63(2)(f)")
        self.assertIn("subject to", report["rule"]["possible_consequence"])
        self.assertIn("neither compensation", report["rule"]["limitations"])

    def test_frustration_factors_do_not_award_or_calculate(self):
        self.assertEqual(self.indicator("65(4)(a)", court_assessing_just_sum_under_65_4=True), "unknown")
        self.assertEqual(self.indicator("65(4)(a)", court_assessing_just_sum_under_65_4=True,
                         beneficiary_incurred_pre_discharge_expenses_for_contract_performance=True), "asserted_match")
        report = analyze({}, section="65(4)(b)")
        self.assertIn("cannot determine", report["rule"]["limitations"])
        self.assertEqual(self.indicator("65(4)(b)", court_assessing_just_sum_under_65_4=True,
                         effect_of_frustration_circumstances_on_benefit_in_question=False), "not_matched")

    def test_schedule_is_static_paraphrase_not_automatic_conversion(self):
        from contract_reasoner.statute import SCHEDULE_2023
        entry = section_index()[-1]
        self.assertEqual(entry["coverage"], "value_paraphrased_only")
        self.assertEqual(entry["schedule_value"]["value_shillings"], 20000)
        self.assertEqual(SCHEDULE_2023["version_date"], "2023-12-31")
        self.assertIn("Cap. 284, Schedule", SCHEDULE_2023["citation"])
        self.assertIn("subsequent amendments", SCHEDULE_2023["limitations"])
        self.assertNotIn("Schedule", available_rules())
        self.assertNotIn("currency point", analyze({}, version_date="2010-05-28")["definitions"])

    def test_new_rules_are_discoverable_and_use_three_valued_conditions(self):
        from contract_reasoner.gap_checks import RULES
        def leaves(condition):
            if isinstance(condition, str): return {condition}
            return set().union(*(leaves(child) for child in next(iter(condition.values()))))
        for section, model in RULES.items():
            with self.subTest(section=section):
                self.assertIn(section, available_rules())
                self.assertEqual(set(model["elements"]), leaves(model["condition"]))
                self.assertEqual(self.indicator(section), "unknown")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], True)), "asserted_match")
                self.assertEqual(self.indicator(section, **dict.fromkeys(model["elements"], False)), "not_matched")
                self.assertIn(section, section_index()[int(section.split("(")[0]) - 1]["formalized_subsections"])


if __name__ == "__main__":
    unittest.main()
