"""Unreviewed Cap. 284 checklists for selected performance provisions."""
from .communication import all_, any_, rule

RULES = {
    "32(1)": rule("32(1)", "Obligation to perform or offer performance", {
        "party_has_contractual_promise": "The party has a respective promise under the contract",
        "performance_not_dispensed_with_or_excused": "Performance is not dispensed with or excused under the Act or other law",
    }, all_("party_has_contractual_promise", "performance_not_dispensed_with_or_excused"),
        "Parties must perform or offer to perform respective promises unless performance is dispensed with or excused.",
        "Possible excuses must be assessed independently; no breach is inferred."),
    "32(2)": rule("32(2)", "Promise and representative after death", {
        "promisor_died_before_performance": "The promisor died before performance",
        "no_contrary_intention_in_contract": "No contrary intention appears from the contract",
    }, all_("promisor_died_before_performance", "no_contrary_intention_in_contract"),
        "The subsection addresses a promise binding a deceased promisor's representative.", "The representative's identity, any contrary intention and relevant law require review."),
    "33(1)": rule("33(1)", "Refusal to accept offer of performance", {
        "promisor_offered_performance_to_promisee": "A promisor offered performance to a promisee",
        "offer_not_accepted": "The offer was not accepted",
        "offer_satisfies_conditions_under_33_2": "The offer satisfies the conditions in section 33(2)",
    }, all_("promisor_offered_performance_to_promisee", "offer_not_accepted"),
        "The subsection states that the promisor is not responsible for non-performance and does not lose rights under the contract in the stated circumstances.",
        "Section 33(2) specifies conditions of an offer of performance. Its conditions are a separate assertion for the optional branches, not inferred from a separate section 33(2) checklist or from an unaccepted offer. Whether other requirements apply and the effect of an unmet condition require review."),
    "33(2)": rule("33(2)", "Conditions of an offer of performance", {
        "offer_unconditional": "The offer is unconditional",
        "reasonable_opportunity_to_verify_ability_and_willingness": "Time, place and circumstances give a reasonable opportunity to verify ability and willingness to perform",
        "delivery_inspection_condition_satisfied_or_not_applicable": "If delivery is offered, the promisee has a reasonable opportunity to inspect what is offered; otherwise the delivery condition is not applicable",
    }, all_("offer_unconditional", "reasonable_opportunity_to_verify_ability_and_willingness", "delivery_inspection_condition_satisfied_or_not_applicable"),
        "The subsection sets conditions for an offer of performance, including a conditional inspection requirement for delivery.",
        "Whether the delivery condition applies and whether the opportunities are reasonable are user assertions, not findings."),
    "33(3)": rule("33(3)", "Offer to one joint promisee", {
        "offer_to_one_of_several_joint_promisees": "An offer of performance is made to one of several joint promisees",
    }, "offer_to_one_of_several_joint_promisees", "The subsection equates its legal consequences with an offer to all joint promisees.", "Check other applicable requirements for the offer."),
    "34": rule("34", "Refusal or inability to perform the whole promise", {
        "party_refuses_or_disables_whole_performance": "A contracting party refuses or disables themself from performing the entire promise",
        "promisee_has_not_signified_continuance": "The promisee has not signified continuance by words or conduct",
    }, all_("party_refuses_or_disables_whole_performance", "promisee_has_not_signified_continuance"),
        "The provision addresses the promisee's option to put an end to the contract, subject to signified continuance.", "The checklist does not exercise an option or determine repudiation."),
    "35": rule("35", "Person to perform a promise", {
        "case_shows_intention_promise_to_be_performed_by_promisor": "The nature of the case shows that the parties intended the promise to be performed by the promisor",
    }, "case_shows_intention_promise_to_be_performed_by_promisor", "The provision addresses performance by a promisor and employment of a competent person by the promisor or representative.",
        "The source says performance by the promisor, and paragraph (b) addresses employing a competent person. Whether the intention requires personal performance and the relationship between the clauses require legal review; no delegation conclusion is made."),
    "36": rule("36", "Acceptance of performance from a third person", {
        "promisee_accepted_performance_from_third_person": "The promisee accepted performance from a third person",
    }, "promisee_accepted_performance_from_third_person", "The provision states that the promisee shall not afterwards enforce performance against the promisor.", "Check the facts, scope of accepted performance and other law before relying on the stated effect."),
    "37(1)": rule("37(1)", "Joint obligation to fulfil promise", {
        "two_or_more_joint_promisors": "Two or more persons made a joint promise",
        "no_contrary_intention_in_contract": "No contrary intention appears in the contract",
    }, all_("two_or_more_joint_promisors", "no_contrary_intention_in_contract"), "The subsection addresses joint promisors' obligation to fulfil the promise.", "A contrary intention cannot be assumed absent from missing facts."),
    "37(2)": rule("37(2)", "Joint obligation after one promisor dies", {
        "joint_promisor_died": "A person who made a joint promise has died",
        "joint_promisor_survives": "A joint promisor survives",
    }, all_("joint_promisor_died", "joint_promisor_survives"), "The subsection addresses performance by the deceased's representative jointly with a surviving promisor.", "Determine the representative and any applicable governing law."),
    "37(3)": rule("37(3)", "Joint obligation after all promisors die", {
        "all_joint_promisors_died": "All persons who made the joint promise have died",
    }, "all_joint_promisors_died", "The subsection addresses joint fulfilment by their representatives.", "Determine the representatives and relevant governing law."),
    "38(1)": rule("38(1)", "Promisee may compel joint promisors", {
        "two_or_more_joint_promisors": "Two or more persons made a joint promise",
        "no_express_agreement_to_contrary": "There is no express agreement to the contrary",
    }, all_("two_or_more_joint_promisors", "no_express_agreement_to_contrary"), "The subsection addresses compelling one or more joint promisors to perform the whole promise.", "Review section 38(2) and the express agreement."),
    "38(2)": rule("38(2)", "Effect of decree against joint promisors", {
        "promisee_sued_one_or_more_joint_promisors": "The promisee sued one or several joint promisors",
        "promisee_obtained_decree": "The promisee obtained a decree against the sued promisor or promisors",
        "further_suit_same_cause_against_other_joint_promisor": "A further suit against another joint promisor arises from the same cause of action",
    }, all_("promisee_sued_one_or_more_joint_promisors", "promisee_obtained_decree", "further_suit_same_cause_against_other_joint_promisor"), "The subsection states that nothing in section 38 is to be construed as permitting a further suit against another joint promisor on the same cause of action in the stated circumstances.", "This does not decide the effect of other law. Assess the decree, parties, cause and procedural law independently."),
    "38(3)": rule("38(3)", "Equal contribution by joint promisors", {
        "joint_promisors": "There are joint promisors",
        "no_contrary_intention_in_contract": "No contrary intention appears from the contract",
    }, all_("joint_promisors", "no_contrary_intention_in_contract"), "The subsection addresses compelling equal contribution to performance.", "Do not infer the applicable intention or amounts."),
    "38(4)": rule("38(4)", "Loss from joint promisor's default in contribution", {
        "joint_promisor_defaults_in_contribution": "A joint promisor defaults in contribution to performance",
    }, "joint_promisor_defaults_in_contribution", "The subsection addresses equal sharing of resulting loss by the other joint promisors.", "Section 38(5) addresses recovery from the defaulting joint promisor."),
    "38(5)": rule("38(5)", "Recovery after contribution default", {
        "joint_promisor_bore_loss_under_38_4": "A joint promisor bore loss under section 38(4)",
    }, "joint_promisor_bore_loss_under_38_4", "The subsection addresses recovery from the defaulting promisor of the amount contributed arising from default.", "The program does not calculate amounts or determine default."),
    "39": rule("39", "Release of a joint promisor", {
        "two_or_more_joint_promisors": "Two or more persons made a joint promise",
        "promisee_released_one_joint_promisor": "The promisee released one joint promisor",
    }, all_("two_or_more_joint_promisors", "promisee_released_one_joint_promisor"), "The provision addresses the effect on the other joint promisors and the released person's responsibility to them.", "The scope and terms of the release require review."),
    "40(1)": rule("40(1)", "Joint rights to claim performance", {
        "promise_to_two_or_more_jointly": "A promise is made to two or more persons jointly",
        "no_contrary_intention_in_contract": "No contrary intention appears in the contract",
    }, all_("promise_to_two_or_more_jointly", "no_contrary_intention_in_contract"), "The subsection addresses the joint right to claim performance.", "Examine the parties and the contract's intention."),
    "40(2)": rule("40(2)", "Joint rights following death of a promisee", {
        "joint_promisee_died": "A person to whom a joint promise was made has died",
        "joint_promisee_survives": "A person to whom the joint promise was made survives",
    }, all_("joint_promisee_died", "joint_promisee_survives"), "The subsection addresses fulfilment to the deceased person's representative jointly with the survivor.", "Determine representatives and applicable law."),
    "41(1)": rule("41(1)", "Performance without request and no time specified", {
        "performance_without_promisee_request": "The promisor is to perform without a request by the promisee",
        "contract_does_not_specify_time": "The contract does not specify a time for performance",
    }, all_("performance_without_promisee_request", "contract_does_not_specify_time"), "The subsection addresses performance within a reasonable time.", "Reasonable time is fact-specific and not calculated by this model."),
    "41(2)": rule("41(2)", "Performance on specific day without request", {
        "specific_performance_day": "The promise is to be performed on a specific day",
        "promisor_undertook_to_perform_without_request": "The promisor undertook to perform without a request",
    }, all_("specific_performance_day", "promisor_undertook_to_perform_without_request"), "The subsection addresses performance during usual business hours on that day at the proper place.", "The proper place and usual hours require fact-specific review."),
    "41(3)": rule("41(3)", "Performance on specific day upon request", {
        "specific_performance_day": "The promise is to be performed on a specific day",
        "promisor_did_not_undertake_without_request": "The promisor did not undertake to perform without a request",
    }, all_("specific_performance_day", "promisor_did_not_undertake_without_request"), "The subsection addresses the promisee applying for performance at a proper place within usual business hours.", "Proper place and usual hours are not determined by this model."),
    "41(4)": rule("41(4)", "Performance without request where place not fixed", {
        "performance_without_promisee_request": "The promise is to be performed without a request",
        "performance_place_not_fixed": "The place for performance is not fixed",
    }, all_("performance_without_promisee_request", "performance_place_not_fixed"), "The subsection addresses the promisor applying for a reasonable place to be appointed by the promisee.", "Reasonableness is fact-specific."),
    "41(5)": rule("41(5)", "Time and manner prescribed or sanctioned", {
        "promisee_prescribed_or_sanctioned_time_or_manner": "The promisee prescribed or sanctioned a time or manner for performance",
    }, "promisee_prescribed_or_sanctioned_time_or_manner", "Subject to section 41, the subsection addresses performance in a manner and at a time prescribed or sanctioned by the promisee.", "The source joins manner and time with 'and'; the combined assertion does not settle whether either may be prescribed or sanctioned independently. Examine the other requirements of section 41 and the scope of the sanction."),
}

# These conditional effects depend on an independently asserted offer qualification.
RULES["33(1)"]["branches"] = [
    {"id": "nonperformance_responsibility",
     "condition": all_("promisor_offered_performance_to_promisee", "offer_not_accepted", "offer_satisfies_conditions_under_33_2"),
     "source_effect_if_applicable": "The subsection states that the promisor is not responsible for non-performance in the stated circumstances."},
    {"id": "preservation_of_rights",
     "condition": all_("promisor_offered_performance_to_promisee", "offer_not_accepted", "offer_satisfies_conditions_under_33_2"),
     "source_effect_if_applicable": "The subsection states that the promisor does not lose rights under the contract in the stated circumstances."},
]
