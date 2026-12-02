"""Unreviewed issue-spotting checklists for Cap. 284 sections 60–66 (2023)."""
from .communication import all_, any_, rule

RULES = {
    "60(1)": rule("60(1)", "Loss or damage caused by breach", {
        "contract_breached": "There was a breach of contract",
        "party_suffered_loss_or_damage_caused_by_breach": "The party suffered loss or damage caused by the breach",
    }, all_("contract_breached", "party_suffered_loss_or_damage_caused_by_breach"),
        "The subsection addresses compensation from the breaching party for caused loss or damage.",
        "Review remoteness under subsection (2), available means of remedy under subsection (4), causation and proof."),
    "60(2)": rule("60(2)", "Remote and indirect loss", {
        "loss_or_damage_remote_and_indirect": "The loss or damage sustained by reason of breach is remote and indirect",
    }, "loss_or_damage_remote_and_indirect", "The subsection addresses exclusion of compensation for remote and indirect loss or damage.",
        "The model follows the wording 'remote and indirect' and does not classify loss or replace judicial interpretation."),
    "60(3)": rule("60(3)", "Failure to discharge contract-like obligation", {
        "obligation_similar_to_contract_incurred": "An obligation similar to one created by contract was incurred",
        "obligation_not_discharged": "The obligation was not discharged",
        "person_injured_by_failure": "A person was injured by that failure",
    }, all_("obligation_similar_to_contract_incurred", "obligation_not_discharged", "person_injured_by_failure"),
        "The subsection addresses compensation as if the obligation had been contractual and breached.", "Do not infer the existence or breach of an actual contract."),
    "60(4)": rule("60(4)", "Means of remedying inconvenience", {
        "estimating_loss_from_breach": "Loss or damage arising from breach is being estimated",
        "means_of_remedying_inconvenience_exist": "Means of remedying inconvenience from non-performance exist",
    }, all_("estimating_loss_from_breach", "means_of_remedying_inconvenience_exist"),
        "The subsection directs that existing means of remedying the inconvenience be taken into account.", "The model does not calculate mitigation or damages."),
    "61(1)": rule("61(1)", "Reasonable compensation where sum or penalty stipulated", {
        "contract_breached": "The contract was breached",
        "sum_named_for_breach": "A sum is named in the contract as payable in case of breach",
        "contract_stipulates_penalty": "The contract contains a stipulation by way of penalty",
    }, all_("contract_breached", any_("sum_named_for_breach", "contract_stipulates_penalty")),
        "The subsection addresses reasonable compensation not exceeding the named sum or penalty, whether or not actual loss is proved.",
        "Reasonableness and proof require review; subsection 61(3) addresses specified instruments. The model does not compute an award."),
    "61(2)": rule("61(2)", "Interest in stipulated penalty", {
        "penalty_under_61_1": "A penalty is stipulated under section 61(1)",
    }, "penalty_under_61_1", "The subsection says the penalty may provide for interest on compensation.", "The existence and enforceability of an interest term require independent review."),
    "61(3)": rule("61(3)", "Specified instruments and public-duty bonds", {
        "condition_of_instrument_breached": "A condition of the instrument was breached",
        "person_entered_bail_bond_recognisance_or_similar_instrument": "The person entered bail, bond, recognisance or an instrument of the same nature",
        "person_gave_public_duty_or_public_interest_bond_under_law_or_government_order": "The person gave a bond for a public duty or act of public interest under law or central or local government orders",
    }, all_("condition_of_instrument_breached", any_("person_entered_bail_bond_recognisance_or_similar_instrument", "person_gave_public_duty_or_public_interest_bond_under_law_or_government_order")),
        "The subsection addresses liability for the whole sum mentioned in the specified instrument, notwithstanding subsections (1) and (2).",
        "The instrument's nature, conditions and breach need legal review."),
    "62": rule("62", "Compensation after rightful rescission", {
        "party_rightfully_rescinded_contract": "The party rightfully rescinded the contract",
        "party_sustained_damage_through_nonfulfilment": "The party sustained damage through non-fulfilment",
    }, all_("party_rightfully_rescinded_contract", "party_sustained_damage_through_nonfulfilment"),
        "The provision addresses compensation for that damage.", "Rightfulness, causation and amount are not determined."),
    "63(1)": rule("63(1)", "Court order for specific performance", {
        "party_to_contract_in_breach": "A party to the contract is in breach",
    }, "party_to_contract_in_breach", "The subsection addresses the other party obtaining a court order for specific performance.",
        "Section 63(2) sets out circumstances affecting entitlement. The model does not determine an order or court discretion."),
    "63(2)": rule("63(2)", "Limits on specific performance", {
        "performance_not_possible_for_person_against_whom_claim_made": "Performance is not possible for the person against whom the claim is made",
        "specific_performance_produces_new_hardship": "Specific performance produces hardship that would not result without it",
        "good_faith_third_party_rights_infringed": "Specific performance infringes third-party rights acquired in good faith",
        "hardship_to_target_disproportionate_to_claimant_benefit": "Hardship to the person against whom the claim is made is out of proportion to the claimant's likely benefit",
        "person_against_whom_claim_made_entitled_to_terminate": "The person against whom the claim is made is entitled at that time to terminate, although in breach",
        "claimant_committed_fundamental_breach": "The claimant committed a fundamental breach of contractual obligations",
    }, any_("performance_not_possible_for_person_against_whom_claim_made", "specific_performance_produces_new_hardship", "good_faith_third_party_rights_infringed", "hardship_to_target_disproportionate_to_claimant_benefit", "person_against_whom_claim_made_entitled_to_terminate", "claimant_committed_fundamental_breach"),
        "The subsection lists circumstances in which a party is not entitled to specific performance.",
        "Paragraph (f) also addresses a non-fundamental breach subject to compensation. The model does not determine entitlement or judicial relief."),
    "64(1)": rule("64(1)", "Third-party enforcement", {
        "person_is_not_party_to_contract": "The person is not a party to the contract",
        "contract_expressly_allows_person_to_enforce_term": "The contract expressly provides that the person may enforce the term",
        "term_confers_benefit_on_person": "A term confers a benefit on the person",
        "proper_construction_does_not_show_no_intent_to_enforce": "Proper construction does not show the parties did not intend third-party enforcement",
    }, all_("person_is_not_party_to_contract", any_("contract_expressly_allows_person_to_enforce_term", all_("term_confers_benefit_on_person", "proper_construction_does_not_show_no_intent_to_enforce"))),
        "The subsection addresses third-party enforcement by express provision or, subject to subsection (2), a term conferring benefit.",
        "Subsections 64(3) and (4), other relevant terms and other law also apply; entitlement is not determined."),
    "64(2)": rule("64(2)", "Construction excluding third-party enforcement", {
        "enforcement_based_on_term_conferring_benefit": "Enforcement relies on section 64(1)(b), a term conferring benefit",
        "proper_construction_shows_no_intent_to_allow_third_party_enforcement": "Proper construction shows the parties did not intend the term to be enforceable by a third party",
    }, all_("enforcement_based_on_term_conferring_benefit", "proper_construction_shows_no_intent_to_allow_third_party_enforcement"),
        "The subsection disapplies section 64(1)(b) in the stated circumstance.", "Construction and any separate express right under subsection (1)(a) require review."),
    "64(3)": rule("64(3)", "Identification of third party", {
        "third_party_expressly_identified_by_name_class_or_description": "The third party is expressly identified in the contract by name, class or description",
    }, "third_party_expressly_identified_by_name_class_or_description",
        "The subsection requires express identification but does not require the third party to exist when the contract is entered.",
        "Identification alone does not establish an enforcement right."),
    "64(4)": rule("64(4)", "Third-party enforcement and other relevant terms", {
        "term_subject_to_and_in_accordance_with_other_relevant_terms": "The term is subject to and in accordance with any other relevant contractual term",
    }, "term_subject_to_and_in_accordance_with_other_relevant_terms",
        "The subsection qualifies the right conferred by section 64 by reference to other relevant terms.",
        "Other prerequisites of section 64 still require review."),
    "64(5)": rule("64(5)", "Remedies available to third party", {
        "third_party_exercises_right_to_enforce_term": "A third party exercises the right to enforce a term",
    }, "third_party_exercises_right_to_enforce_term", "The subsection addresses remedies and rules available as if the third party had been a contracting party.",
        "This does not establish that a right or a particular remedy exists."),
    "64(6)": rule("64(6)", "Enforcement of exclusion or limitation", {
        "contract_term_excludes_or_limits_liability": "The contractual term excludes or limits liability in relation to a matter",
    }, "contract_term_excludes_or_limits_liability", "The subsection addresses construction of enforcement as a third party availing themself of the exclusion or limitation.",
        "Interpretation and validity of the term require independent review."),
    "65(1)": rule("65(1)", "Discharge by frustration", {
        "contract_became_impossible_to_perform": "The contract became impossible to perform",
        "contract_frustrated": "The contract is frustrated",
        "party_cannot_show_other_party_assumed_impossibility_risk": "A party cannot show the other party assumed the risk of impossibility",
    }, all_(any_("contract_became_impossible_to_perform", "contract_frustrated"), "party_cannot_show_other_party_assumed_impossibility_risk"),
        "The subsection addresses discharge of parties from further performance.",
        "An inability to show assumed risk is not the same as a finding that risk was not assumed. Verify frustration and section 24."),
    "65(2)": rule("65(2)", "Sums paid or payable before discharge", {
        "parties_discharged_under_65_1": "The parties were discharged under section 65(1)",
        "sum_paid_under_contract_before_discharge": "A sum was paid to a party under the contract before discharge",
        "sum_payable_under_contract_before_discharge": "A sum was payable to a party under the contract before discharge",
    }, all_("parties_discharged_under_65_1", any_("sum_paid_under_contract_before_discharge", "sum_payable_under_contract_before_discharge")),
        "The subsection addresses recovery of sums paid and cessation of sums payable before discharge.",
        "The branches refer to sums that may be distinct; no contradiction or accounting reconciliation is inferred. Sections 65(3)–(7) contain additional qualifications and court discretion; no amount is computed."),
    "65(3)": rule("65(3)", "Expenses and sums after discharge", {
        "sum_paid_or_payable_under_65_2": "A sum was paid or payable under section 65(2)",
        "recipient_incurred_pre_discharge_performance_expenses": "The recipient incurred pre-discharge expenses in or for performance",
        "court_considers_retention_or_recovery_just": "The court considers retention or recovery just having regard to all circumstances",
    }, all_("sum_paid_or_payable_under_65_2", "recipient_incurred_pre_discharge_performance_expenses", "court_considers_retention_or_recovery_just"),
        "The subsection addresses a court allowing retention or recovery not exceeding expenses incurred.", "Judicial discretion, expenses and caps are not evaluated by the model."),
    "65(4)": rule("65(4)", "Valuable benefit before discharge", {
        "party_obtained_valuable_benefit_before_discharge": "A party obtained a valuable benefit before discharge",
        "benefit_by_reason_of_something_done_by_other_party": "The benefit was obtained by reason of anything done by another party to the contract",
        "benefit_by_reason_of_something_done_for_performance": "The benefit was obtained by reason of anything done for the purpose of performing the contract",
        "benefit_not_payment_of_money_to_which_65_3_applies": "The benefit is not a money payment to which section 65(3) applies",
        "court_considers_sum_just": "The court considers a sum just in all circumstances",
    }, all_("party_obtained_valuable_benefit_before_discharge", any_("benefit_by_reason_of_something_done_by_other_party", "benefit_by_reason_of_something_done_for_performance"), "benefit_not_payment_of_money_to_which_65_3_applies", "court_considers_sum_just"),
        "The subsection addresses recovery of a court-assessed sum not exceeding the benefit's value, considering stated factors.",
        "The source's joined 'by any other party to the contract or for the purpose of the performance' wording is modeled as alternative assertions; its construction and identification of the recovering party require review. Subparagraphs (a) and (b) identify relevant expenses and frustration effects. No valuation or judicial determination is made."),
    "65(5)": rule("65(5)", "Estimate of expenses under section 65(4)", {
        "court_estimating_expenses_for_65_4": "The court is estimating a party's expenses for section 65(4)",
    }, "court_estimating_expenses_for_65_4", "The subsection addresses reasonable overheads and personally performed work or services in the estimate.",
        "The model does not determine reasonableness or the estimate."),
    "65(6)": rule("65(6)", "Insurance sums after frustration", {
        "court_considering_recovery_or_retention_under_65": "The court is considering recovery or retention under section 65",
        "insurance_sum_payable_by_reason_of_frustration": "A sum became payable under insurance because of the frustrating circumstances",
        "no_insurance_obligation_under_express_term_or_law": "No obligation to insure was imposed by an express term or by or under law",
    }, all_("court_considering_recovery_or_retention_under_65", "insurance_sum_payable_by_reason_of_frustration", "no_insurance_obligation_under_express_term_or_law"),
        "The subsection addresses when the court must not take such insurance sums into account.", "Check any obligation to insure and its source; no exclusion is inferred from missing information."),
    "65(7)": rule("65(7)", "Benefit conferred on another person", {
        "person_assumed_obligations_in_consideration_of_benefit_conferred_by_party": "A person assumed contractual obligations in consideration of a party conferring a benefit on any person",
        "court_considers_treatment_just_in_all_circumstances": "The court considers the treatment just in all circumstances",
    }, all_("person_assumed_obligations_in_consideration_of_benefit_conferred_by_party", "court_considers_treatment_just_in_all_circumstances"),
        "The subsection addresses court treatment of the conferred benefit for purposes of section 65(3).",
        "The recipient need not be a contracting party. The court's discretion and the wording's cross-reference must be verified."),
    "66": rule("66", "Variation by agreement, dealing or custom", {
        "right_duty_or_liability_would_arise_under_contract": "A right, duty or liability would arise under the agreement or contract",
        "express_agreement_varies_it": "Express agreement varies it",
        "course_of_dealing_varies_it": "The parties' course of dealing varies it",
        "usage_or_custom_binding_both_parties_varies_it": "A usage or custom binding both parties varies it",
    }, all_("right_duty_or_liability_would_arise_under_contract", any_("express_agreement_varies_it", "course_of_dealing_varies_it", "usage_or_custom_binding_both_parties_varies_it")),
        "The provision addresses variation by express agreement, course of dealing or qualifying usage or custom.",
        "No variation or binding custom is inferred."),
}

# Separate conditional effects do not decide restitution or discharge.
RULES["65(2)"]["branches"] = [
    {"id": "sum_paid",
     "condition": all_("parties_discharged_under_65_1", "sum_paid_under_contract_before_discharge"),
     "source_effect_if_applicable": "The subsection addresses recovery of a sum paid to a party under the contract before discharge, as money received by that party for their use."},
    {"id": "sum_payable",
     "condition": all_("parties_discharged_under_65_1", "sum_payable_under_contract_before_discharge"),
     "source_effect_if_applicable": "The subsection addresses a sum payable to a party under the contract before discharge ceasing to be payable."},
]
