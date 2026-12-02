"""Unreviewed issue-spotting checklists for Cap. 284, sections 42–59 (2023)."""
from .communication import all_, any_, rule

RULES = {
    "42": rule("42", "Simultaneous reciprocal promises", {
        "reciprocal_promises_to_be_performed_simultaneously": "The contract consists of reciprocal promises to be performed simultaneously",
        "promisee_not_ready_to_perform": "The promisee is not ready to perform the reciprocal promise",
        "promisee_not_willing_to_perform": "The promisee is not willing to perform the reciprocal promise",
    }, all_("reciprocal_promises_to_be_performed_simultaneously", any_("promisee_not_ready_to_perform", "promisee_not_willing_to_perform")),
        "The provision addresses when the promisor need not perform a simultaneous reciprocal promise.",
        "Readiness, willingness, timing and any other grounds require independent review."),
    "43": rule("43", "Order of reciprocal performance", {
        "contract_contains_reciprocal_promises": "The contract contains reciprocal promises",
        "contract_expressly_fixes_order": "The contract expressly fixes the order of performance",
        "performance_in_expressly_fixed_order": "Performance is in the order expressly fixed by the contract",
        "contract_does_not_expressly_fix_order": "The contract does not expressly fix the order of performance",
        "performance_in_order_required_by_transaction_nature": "Performance is in the order required by the nature of the transaction",
    }, all_("contract_contains_reciprocal_promises", any_(all_("contract_expressly_fixes_order", "performance_in_expressly_fixed_order"), all_("contract_does_not_expressly_fix_order", "performance_in_order_required_by_transaction_nature"))),
        "The provision addresses performance in the order expressly fixed, or where none is expressly fixed, the order required by the transaction's nature.",
        "This partial check does not determine the terms, the required order, whether performance occurred, the consequences of non-compliance, or any legal duty; these are user assertions requiring independent review."),
    "44(1)": rule("44(1)", "Prevention of reciprocal performance", {
        "contract_contains_reciprocal_promises": "The contract contains reciprocal promises",
        "party_prevented_other_party_performing": "One party prevented the other from performing their promise",
    }, all_("contract_contains_reciprocal_promises", "party_prevented_other_party_performing"),
        "The subsection addresses voidability at the prevented party's option.",
        "No prevention, causation or election is inferred; consider subsection 44(2)."),
    "44(2)": rule("44(2)", "Loss from prevented reciprocal performance", {
        "prevention_under_44_1": "Prevention falls within section 44(1)",
        "party_sustained_loss_from_nonperformance": "The party sustained loss from non-performance of the promise",
    }, all_("prevention_under_44_1", "party_sustained_loss_from_nonperformance"),
        "The subsection addresses compensation from the other party for the resulting loss.", "Causation, loss and amount require review."),
    "45": rule("45", "Default in dependent reciprocal performance", {
        "contract_contains_reciprocal_promises": "The contract contains reciprocal promises",
        "one_reciprocal_promise_cannot_be_performed": "One reciprocal promise cannot be performed",
        "performance_cannot_be_claimed_until_other_performed": "Performance of one promise cannot be claimed until the other is performed",
        "promisor_of_other_promise_failed_to_perform": "The promisor of the other promise failed to perform it",
    }, all_("contract_contains_reciprocal_promises", any_("one_reciprocal_promise_cannot_be_performed", "performance_cannot_be_claimed_until_other_performed"), "promisor_of_other_promise_failed_to_perform"),
        "The provision addresses the defaulting promisor's claim for reciprocal performance and compensation for resulting loss.",
        "The source's 'or' wording is ambiguous; this checklist assumes the other promisor's failure applies to both alternatives and does not settle that construction. Relationship, causation and loss require review."),
    "46(1)": rule("46(1)", "Delay where time is of the essence", {
        "promise_to_perform_by_specified_time": "A party promised performance at or before a specified time",
        "failed_to_perform_on_time": "The party failed to perform at or before that time",
        "parties_intended_time_to_be_of_essence": "The parties intended time to be of the essence",
    }, all_("promise_to_perform_by_specified_time", "failed_to_perform_on_time", "parties_intended_time_to_be_of_essence"),
        "The subsection addresses voidability of the contract or unperformed part at the promisee's option.",
        "The parties' intention and any election are not inferred; review subsections 46(3)–(4)."),
    "46(2)": rule("46(2)", "Delay where time is not of the essence", {
        "promise_to_perform_by_specified_time": "A party promised performance at or before a specified time",
        "failed_to_perform_on_time": "The party failed to perform at or before that time",
        "parties_did_not_intend_time_to_be_of_essence": "The parties did not intend time to be of the essence",
        "promisee_suffered_loss_occasioned_by_failure": "The promisee suffered loss occasioned by the failure to perform on time",
    }, all_("promise_to_perform_by_specified_time", "failed_to_perform_on_time", "parties_did_not_intend_time_to_be_of_essence"),
        "The subsection states that the contract does not become voidable by the failure and addresses compensation for loss occasioned to the promisee by the failure.",
        "The non-voidability issue and the loss issue are separate. Loss, causation and the parties' intention require separate assessment; other grounds for voidability or compensation are not decided."),
    "46(3)": rule("46(3)", "Acceptance of late performance without notice", {
        "contract_voidable_for_failure_at_agreed_time": "The contract is voidable due to failure to perform at the agreed time",
        "promisee_accepted_performance_at_other_time": "The promisee accepted performance at another time",
        "no_notice_of_intention_to_claim_when_accepting": "At acceptance the promisee did not give notice of intention to claim compensation",
    }, all_("contract_voidable_for_failure_at_agreed_time", "promisee_accepted_performance_at_other_time", "no_notice_of_intention_to_claim_when_accepting"),
        "The subsection states that the promisee shall not claim compensation for loss occasioned by non-performance at the agreed time, subject to subsection (4).",
        "Section 46(4) disapplies subsection (3) when the specified notice is given; notice is not inferred from silence. This does not determine an actual claim or other rights."),
    "46(4)": rule("46(4)", "Notice when accepting late performance", {
        "contract_voidable_for_failure_at_agreed_time": "The contract is voidable due to failure to perform at the agreed time",
        "promisee_accepted_performance_at_other_time": "The promisee accepted performance at a time other than agreed",
        "notice_of_intention_to_claim_given_at_acceptance": "At acceptance the promisee notified the promisor of intention to claim compensation",
    }, all_("contract_voidable_for_failure_at_agreed_time", "promisee_accepted_performance_at_other_time", "notice_of_intention_to_claim_given_at_acceptance"),
        "The subsection disapplies section 46(3) when the specified notice is given.", "It does not itself establish a claim or its amount."),
    "47": rule("47", "Application of accepted payment where debtor indicates debt", {
        "debtor_owes_several_distinct_debts_to_person": "A debtor owes several distinct debts to one person",
        "debtor_made_payment_to_person": "The debtor made a payment to that person",
        "payment_accepted": "The payment was accepted",
        "debtor_expressly_indicated_particular_debt": "The debtor expressly indicated the particular debt",
        "circumstances_imply_particular_debt": "The circumstances imply payment is for a particular debt",
    }, all_("debtor_owes_several_distinct_debts_to_person", "debtor_made_payment_to_person", "payment_accepted", any_("debtor_expressly_indicated_particular_debt", "circumstances_imply_particular_debt")),
        "The provision addresses applying the accepted payment to the indicated debt.", "Actual appropriation and competing rights require review."),
    "48": rule("48", "Application where debtor gives no indication", {
        "debtor_made_payment": "The debtor made a payment",
        "debtor_did_not_indicate_debt": "The debtor omitted to indicate the debt to which payment applies",
        "no_circumstances_indicate_debt": "No circumstances indicate the debt to which payment applies",
        "lawful_debt_actually_due_and_payable_by_debtor": "A lawful debt is actually due to the creditor and payable by the debtor",
    }, all_("debtor_made_payment", "debtor_did_not_indicate_debt", "no_circumstances_indicate_debt", "lawful_debt_actually_due_and_payable_by_debtor"),
        "The provision addresses the creditor's discretion to apply payment to a qualifying debt, whether or not recovery is limitation-barred.",
        "The creditor's selection is not a prerequisite for this discretion; neither selection nor an actual appropriation is inferred. The model does not determine that a particular debt is due, payable or lawful."),
    "49(1)": rule("49(1)", "Application where neither party appropriates", {
        "neither_party_made_appropriation": "Neither contracting party made an appropriation",
        "payment_exists_to_be_applied": "There is a payment to be applied to the debts",
    }, all_("neither_party_made_appropriation", "payment_exists_to_be_applied"), "The subsection addresses application of payment in order of time, whether or not recovery is limitation-barred.",
        "The existence of payment and debts and the absence of an appropriation are not inferred. Equal-standing debts are addressed by section 49(2); the 2023 web transcription contains apparent typographical errors in subsection (1), so verify the authoritative text."),
    "49(2)": rule("49(2)", "Debts of equal standing", {
        "neither_party_made_appropriation": "Neither contracting party made an appropriation",
        "payment_exists_to_be_applied": "There is a payment to be applied to the debts",
        "debts_of_equal_standing": "The debts are of equal standing",
    }, all_("neither_party_made_appropriation", "payment_exists_to_be_applied", "debts_of_equal_standing"), "The subsection addresses proportional application to debts of equal standing.",
        "The checklist carries the no-appropriation context of subsection (1) into subsection (2), whose wording does not repeat it; that construction requires review. The model does not compute the distribution."),
    "50": rule("50", "Novation, rescission or alteration by agreement", {
        "parties_agree_substitute_new_contract": "The parties agree to substitute a new contract for the original",
        "parties_agree_rescind_original_contract": "The parties agree to rescind the original contract",
        "parties_agree_alter_original_contract": "The parties agree to alter the original contract",
    }, any_("parties_agree_substitute_new_contract", "parties_agree_rescind_original_contract", "parties_agree_alter_original_contract"),
        "The provision states that the original contract need not be performed in the stated circumstances.", "The nature and validity of the parties' agreement and the status of any substitute or altered obligations require review."),
    "51": rule("51", "Promisee's remission, extension or satisfaction", {
        "promisee_dispenses_with_or_remits_performance": "The promisee dispenses with or remits performance wholly or partly",
        "promisee_extends_performance_time": "The promisee extends the time for performance",
        "promisee_accepts_other_satisfaction": "The promisee accepts another satisfaction in place of the promise",
    }, any_("promisee_dispenses_with_or_remits_performance", "promisee_extends_performance_time", "promisee_accepts_other_satisfaction"),
        "The provision addresses acts a promisee may undertake in relation to performance.", "Scope, intent and the existence of each act are asserted, not inferred."),
    "52(1)": rule("52(1)", "Rescission at option of entitled party", {
        "contract_voidable_at_rescinding_persons_option": "The contract is voidable at the rescinding person's option",
        "entitled_person_rescinded": "That person rescinded the contract",
    }, all_("contract_voidable_at_rescinding_persons_option", "entitled_person_rescinded"),
        "The subsection states that the other party need not perform any promise contained in the contract after rescission in the stated circumstances.", "Whether the contract was voidable and rescission effective must be reviewed; subsection 52(2) separately addresses restoration."),
    "52(2)": rule("52(2)", "Restoration of benefit on rescission", {
        "party_rescinded_voidable_contract": "A party rescinded a voidable contract",
        "party_received_benefit_from_other_party": "That party received a benefit from the other party",
    }, all_("party_rescinded_voidable_contract", "party_received_benefit_from_other_party"),
        "The subsection addresses restoration of the benefit to the person from whom it was received.", "No benefit or amount is inferred."),
    "53(1)": rule("53(1)", "Advantage under void agreement or contract", {
        "agreement_found_void": "The agreement is found to be void",
        "contract_became_void": "The contract became void",
        "person_received_advantage_under_agreement_or_contract": "A person received an advantage under that agreement or contract",
    }, all_(any_("agreement_found_void", "contract_became_void"), "person_received_advantage_under_agreement_or_contract"),
        "The subsection addresses restoration of the advantage or compensation to the person from whom it was received.",
        "Check other provisions, court orders and appropriate valuation."),
    "53(2)": rule("53(2)", "Court discretion on expenses when contract becomes void", {
        "party_incurred_performance_expenses": "A party incurred expenses for performance of a contract",
        "contract_became_void_after_performance_under_24_2": "The contract became void after performance under section 24(2)",
        "court_considers_order_just_in_all_circumstances": "The court considers the relevant order just in all circumstances",
    }, all_("party_incurred_performance_expenses", "contract_became_void_after_performance_under_24_2", "court_considers_order_just_in_all_circumstances"),
        "The subsection lists possible court orders concerning advantages, discharge and recovery, subject to stated limits.",
        "The program cannot exercise judicial discretion or calculate expenses; read paragraphs (a)–(c)."),
    "54": rule("54", "Communicating rescission of a voidable contract", {
        "rescission_of_voidable_contract": "A voidable contract is being rescinded",
    }, "rescission_of_voidable_contract", "The provision addresses communication in the manner applicable to revocation of an offer, subject to the Act.",
        "Communication and effectiveness must be separately assessed under relevant provisions."),
    "55": rule("55", "Promisee failing to afford reasonable facilities", {
        "promisee_neglected_or_refused_reasonable_facilities": "The promisee neglected or refused to afford reasonable facilities for the promisor's performance",
    }, "promisee_neglected_or_refused_reasonable_facilities", "The provision addresses exemption of the promisor arising from that neglect or refusal.",
        "The 2023 source states that the promisor is exempted by the promisee's neglect or refusal 'to perform the promise'; its wording, reasonableness, causation and scope of any exemption require review. The wording is not silently corrected."),
    "56": rule("56", "Necessaries supplied to incapable person or dependent", {
        "person_incapable_of_contracting": "The person is incapable of entering into a contract",
        "necessaries_supplied_to_person_or_legal_dependent": "Another person supplied necessaries to that person or someone they are legally bound to support",
        "necessaries_suited_to_condition_in_life": "The necessaries were suited to the relevant person's condition in life",
    }, all_("person_incapable_of_contracting", "necessaries_supplied_to_person_or_legal_dependent", "necessaries_suited_to_condition_in_life"),
        "The provision addresses the supplier's reimbursement from the incapable person's property.",
        "Capacity, necessity, suitability and recovery from property—not an assumed personal debt—require review."),
    "57(1)": rule("57(1)", "Benefit of non-gratuitous act or delivery", {
        "person_lawfully_did_or_delivered_thing_for_another": "A person lawfully did or delivered something for another",
        "not_intended_gratuitously": "The person did not intend to act gratuitously",
        "other_person_enjoyed_benefit": "The other person enjoyed the benefit",
    }, all_("person_lawfully_did_or_delivered_thing_for_another", "not_intended_gratuitously", "other_person_enjoyed_benefit"),
        "The subsection addresses compensation or restoration for a non-gratuitous benefit.",
        "Section 57(2) expressly excludes compensation where the person sought to be charged had no opportunity to accept or reject the benefit; it does not expressly mention restoration. Their interaction, including the wording about compensation or restoration, requires review. This checklist does not infer an opportunity or determine either remedy."),
    "57(2)": rule("57(2)", "No opportunity to accept or reject benefit", {
        "person_sought_to_be_charged_had_no_opportunity_to_accept_or_reject": "The person sought to be charged had no opportunity to accept or reject the benefit",
    }, "person_sought_to_be_charged_had_no_opportunity_to_accept_or_reject", "The subsection addresses the exclusion of compensation in that circumstance.", "Whether an opportunity existed requires factual review. The subsection expressly mentions compensation, not restoration; the effect on restoration requires independent interpretation."),
    "58": rule("58", "Responsibilities of finder of goods", {
        "person_found_goods_belonging_to_another": "The person found goods belonging to another",
        "person_took_goods_into_custody": "The person took the goods into custody",
    }, all_("person_found_goods_belonging_to_another", "person_took_goods_into_custody"),
        "The provision refers to the responsibilities of a bailee under Part IX.", "The duties in Part IX are not inferred automatically."),
    "59": rule("59", "Money or thing delivered by mistake", {
        "money_paid_by_mistake": "Money was paid to the person by mistake",
        "thing_delivered_by_mistake": "A thing was delivered to the person by mistake",
    }, any_("money_paid_by_mistake", "thing_delivered_by_mistake"),
        "The provision addresses repayment or return of the money or thing.", "Mistake, receipt and applicable defenses require review."),
}

# Contradictory user assertions about the same contract cannot both be true.
RULES["43"]["conflicts"] = [["contract_expressly_fixes_order", "contract_does_not_expressly_fix_order"]]

# The compensation issue requires a separate loss assertion; no outcome is decided.
RULES["46(2)"]["branches"] = [
    {"id": "non_voidability_by_failure",
     "condition": all_("promise_to_perform_by_specified_time", "failed_to_perform_on_time", "parties_did_not_intend_time_to_be_of_essence"),
     "source_effect_if_applicable": "The subsection states that the contract does not become voidable by the failure to do the promised thing at or before the specified time."},
    {"id": "loss_compensation",
     "condition": all_("promise_to_perform_by_specified_time", "failed_to_perform_on_time", "parties_did_not_intend_time_to_be_of_essence", "promisee_suffered_loss_occasioned_by_failure"),
     "source_effect_if_applicable": "The subsection addresses compensation from the promisor for loss occasioned to the promisee by the failure."},
]
