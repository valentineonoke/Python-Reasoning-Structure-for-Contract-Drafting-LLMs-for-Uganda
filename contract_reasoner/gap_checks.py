"""Unreviewed 2023 Cap. 284 issue checks for previously indexed provisions.

Generic or interpretive propositions are navigation checklists, not legal
findings. Court discretion and outcomes are never inferred from missing facts.
"""
from .communication import all_, any_, rule

RULES = {
    "8(1)": rule("8(1)", "Express or implied promise", {
        "promise_in_question": "A promise is in question",
    }, "promise_in_question", "The subsection states that a promise may be express or implied.",
        "Sections 8(2)–(3) describe the respective forms. No promise or classification is inferred."),
    "9(2)": rule("9(2)", "Possible forms of a contract", {
        "contract_in_question": "A contract is in question",
    }, "contract_in_question", "The subsection states that a contract may be oral, written, partly oral and partly written, or implied from conduct.",
        "This is not a general exemption from writing requirements: review sections 9(5)–(6), other applicable law and contract formation."),
    "9(4)": rule("9(4)", "Saving for other Ugandan contract law", {
        "other_ugandan_law_relating_to_contracts_in_question": "Other Ugandan law relating to contracts by corporations or generally is in question",
    }, "other_ugandan_law_relating_to_contracts_in_question", "The subsection states that nothing in the Act affects that law.",
        "The model does not identify applicable law or determine the saving's application."),
    "9(7)": rule("9(7)", "Guarantee and indemnity meaning for section 9", {
        "meaning_of_guarantee_or_indemnity_for_section_9_in_question": "The meaning of guarantee or indemnity for section 9 is in question",
    }, "meaning_of_guarantee_or_indemnity_for_section_9_in_question", "The subsection refers to the meanings assigned in Part VIII.",
        "Consult the section 67 definitions and their contextual qualification. Section 9(6)'s writing requirement and section 67's wording both require review."),
    "13(4)": rule("13(4)", "Saving for Evidence Act section 111", {
        "undue_influence_burden_under_13_3_in_question": "The burden under section 13(3) is in question",
    }, "undue_influence_burden_under_13_3_in_question", "The subsection states that section 13(3) does not affect section 111 of the Evidence Act.",
        "The referenced Evidence Act provision, its edition and current numbering require verification; the model does not decide evidentiary burden."),
    "35(a)": rule("35(a)", "Performance by promisor", {
        "case_shows_intention_promise_to_be_performed_by_promisor": "The nature of the case shows that the parties intended the promise to be performed by the promisor",
    }, "case_shows_intention_promise_to_be_performed_by_promisor", "The paragraph addresses performance by the promisor.",
        "The relationship between this paragraph and section 35(b), which permits employment of a competent person, requires interpretation; no personal-performance conclusion is inferred."),
    "35(b)": rule("35(b)", "Employment of competent performer", {
        "case_shows_intention_promise_to_be_performed_by_promisor": "The nature of the case shows that the parties intended the promise to be performed by the promisor",
        "competent_person_employed_by_promisor_or_representative": "The promisor or the promisor's representative employs a competent person to perform the promise",
    }, all_("case_shows_intention_promise_to_be_performed_by_promisor", "competent_person_employed_by_promisor_or_representative"),
        "The paragraph addresses employment of a competent person by the promisor or representative.",
        "The source uses the same introductory condition for paragraphs (a) and (b); their relationship and competence require review."),
    "39(a)": rule("39(a)", "Release does not discharge other joint promisor", {
        "two_or_more_persons_made_joint_promise": "Two or more persons made a joint promise",
        "promisee_released_one_joint_promisor": "The promisee released one joint promisor",
    }, all_("two_or_more_persons_made_joint_promise", "promisee_released_one_joint_promisor"),
        "The paragraph addresses the release not discharging the other joint promisor.", "The release and other grounds of discharge require review."),
    "39(b)": rule("39(b)", "Released joint promisor's responsibility to other", {
        "two_or_more_persons_made_joint_promise": "Two or more persons made a joint promise",
        "promisee_released_one_joint_promisor": "The promisee released one joint promisor",
    }, all_("two_or_more_persons_made_joint_promise", "promisee_released_one_joint_promisor"),
        "The paragraph addresses the release not freeing the released joint promisor from responsibility to the other joint promisor.", "The scope and amount of any responsibility require review."),
    "40(3)": rule("40(3)", "Joint promisors' representatives where promisors die", {
        "persons_who_made_joint_promise_died": "The persons who made a joint promise died",
    }, "persons_who_made_joint_promise_died", "The subsection addresses joint fulfilment of their obligations by their representatives.",
        "The 2023 source uses the words 'persons who make a joint promise' despite this section's joint-rights heading; compare section 37(3) and verify the text and its application. Do not silently substitute promisees."),
    "41(6)": rule("41(6)", "Proper time and place are factual questions", {
        "proper_time_or_place_determination_in_question": "Determination of proper time or proper place is in question",
    }, "proper_time_or_place_determination_in_question", "The subsection says proper time or place is a question of fact in each case.",
        "The model cannot determine the proper time or place."),
    "53(2)(a)": rule("53(2)(a)", "Court allowance to retain an advantage", {
        "expenses_incurred_for_contract_performance": "A party incurred expenses for performance of the contract",
        "contract_became_void_after_performance_under_24_2": "The contract became void after performance under section 24(2)",
        "other_party_received_advantage": "The other party received an advantage",
        "court_considers_order_just_in_all_circumstances": "The court considers the order just in all the circumstances",
    }, all_("expenses_incurred_for_contract_performance", "contract_became_void_after_performance_under_24_2", "other_party_received_advantage", "court_considers_order_just_in_all_circumstances"),
        "The paragraph addresses court allowance to the other party to retain all or part of an advantage received.",
        "No court decision or permitted portion is inferred; the wording of the introductory clause and section 24(2) require review."),
    "53(2)(b)": rule("53(2)(b)", "Court discharge from compensation for expenses", {
        "expenses_incurred_for_contract_performance": "A party incurred expenses for performance of the contract",
        "contract_became_void_after_performance_under_24_2": "The contract became void after performance under section 24(2)",
        "court_considers_order_just_in_all_circumstances": "The court considers the order just in all the circumstances",
    }, all_("expenses_incurred_for_contract_performance", "contract_became_void_after_performance_under_24_2", "court_considers_order_just_in_all_circumstances"),
        "The paragraph addresses court discharge of the other party, wholly or partly, from compensation for incurred expenses.",
        "No obligation to compensate, court order or amount is inferred."),
    "53(2)(c)": rule("53(2)(c)", "Court order for recovery within expense limit", {
        "expenses_incurred_for_contract_performance": "A party incurred expenses for performance of the contract",
        "contract_became_void_after_performance_under_24_2": "The contract became void after performance under section 24(2)",
        "court_considers_order_just_in_all_circumstances": "The court considers the order just in all the circumstances",
        "recovery_not_greater_in_value_than_expenses_incurred": "The value proposed for recovery is not greater than expenses incurred",
    }, all_("expenses_incurred_for_contract_performance", "contract_became_void_after_performance_under_24_2", "court_considers_order_just_in_all_circumstances", "recovery_not_greater_in_value_than_expenses_incurred"),
        "The paragraph addresses an order for recovery of all or part of payments, discharge or other advantages, not greater in value than incurred expenses.",
        "Court discretion, value and cap are not computed; review the exact reference to payments, discharge or other advantages."),
    "63(2)(f)": rule("63(2)(f)", "Claimant's fundamental or non-fundamental breach", {
        "claimant_committed_fundamental_breach": "The claimant committed a fundamental breach of contractual obligations",
        "claimant_committed_nonfundamental_breach": "The claimant committed a breach of contractual obligations that is not fundamental",
    }, any_("claimant_committed_fundamental_breach", "claimant_committed_nonfundamental_breach"),
        "The paragraph addresses non-entitlement following a fundamental breach and availability after a non-fundamental breach subject to the claimant paying compensation.",
        "The branches have different effects and can concern distinct breaches; the model does not decide classification or whether assertions refer to the same breach; neither compensation, entitlement nor a court order is inferred. Review all of section 63(2) and applicable law."),
    "65(4)(a)": rule("65(4)(a)", "Beneficiary expenses when court assesses just sum", {
        "court_assessing_just_sum_under_65_4": "The court is assessing a just sum under section 65(4)",
        "beneficiary_incurred_pre_discharge_expenses_for_contract_performance": "Before discharge the benefiting party incurred expenses for contract performance",
    }, all_("court_assessing_just_sum_under_65_4", "beneficiary_incurred_pre_discharge_expenses_for_contract_performance"),
        "The paragraph identifies those expenses, including qualifying sums retained or recoverable under section 65(3), as a factor for the court.",
        "The paragraph does not itself authorize a payment or calculate a sum; whether and how sums qualify requires review."),
    "65(4)(b)": rule("65(4)(b)", "Frustration's effect on valuable benefit", {
        "court_assessing_just_sum_under_65_4": "The court is assessing a just sum under section 65(4)",
        "effect_of_frustration_circumstances_on_benefit_in_question": "The effect of the frustrating circumstances on that benefit is in question",
    }, all_("court_assessing_just_sum_under_65_4", "effect_of_frustration_circumstances_on_benefit_in_question"),
        "The paragraph identifies the effect on the benefit of the circumstances giving rise to frustration as a factor for the court.",
        "The program cannot determine the effect or judicial assessment."),
}

# Fundamental and non-fundamental breaches have distinct stated effects.
RULES["63(2)(f)"]["branches"] = [
    {"id": "fundamental_breach", "condition": "claimant_committed_fundamental_breach",
     "source_effect_if_applicable": "The paragraph addresses non-entitlement to specific performance where the claimant committed a fundamental breach of contractual obligations."},
    {"id": "nonfundamental_breach", "condition": "claimant_committed_nonfundamental_breach",
     "source_effect_if_applicable": "The paragraph addresses specific performance following a non-fundamental breach subject to the claimant paying compensation for that breach; other limits require review."},
]
