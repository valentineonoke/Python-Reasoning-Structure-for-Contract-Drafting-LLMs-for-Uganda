"""Unreviewed, partial Cap. 284 Part IX issue checklists (2023), sections 88–106."""
from .communication import all_, any_, rule

RULES = {
    "88": rule("88", "Goods held as bailee under another contract", {
        "person_possesses_goods_under_another_contract": "The person possesses the goods under another contract",
        "person_holds_goods_as_bailee": "The person holds the goods as bailee",
    }, all_("person_possesses_goods_under_another_contract", "person_holds_goods_as_bailee"),
        "The provision addresses the person's position as bailee under the existing contract and the owner's position as bailor, although goods may not have been delivered by way of bailment.",
        "Whether the person holds as bailee and the terms of the existing contract require review."),
    "89": rule("89", "Delivery of goods to bailee", {
        "act_puts_goods_in_intended_bailee_possession": "An act has the effect of putting the goods in the intended bailee's possession",
        "act_puts_goods_in_authorised_person_possession": "An act has the effect of putting the goods in the possession of a person authorised to hold them for the bailee",
    }, any_("act_puts_goods_in_intended_bailee_possession", "act_puts_goods_in_authorised_person_possession"),
        "The provision addresses a way delivery of goods to a bailee may be made.", "Possession, authority and existence of a bailment are not inferred."),
    "90(1)": rule("90(1)", "Bailor disclosure of known fault", {
        "fault_in_bailed_goods": "There is a fault in the bailed goods",
        "bailor_aware_of_fault": "The bailor is aware of the fault",
        "fault_materially_interferes_with_use": "The fault materially interferes with use of the goods",
        "fault_exposes_bailee_to_extraordinary_risk": "The fault exposes the bailee to extraordinary risk",
    }, all_("fault_in_bailed_goods", "bailor_aware_of_fault", any_("fault_materially_interferes_with_use", "fault_exposes_bailee_to_extraordinary_risk")),
        "The subsection addresses a bailor's duty to disclose a qualifying known fault to the bailee.",
        "A qualifying fault, awareness and disclosure are not inferred; subsection 90(3) separately addresses goods bailed for hire."),
    "90(2)": rule("90(2)", "Damage from undisclosed fault", {
        "disclosure_required_under_90_1": "Disclosure was required under section 90(1)",
        "bailor_did_not_make_required_disclosure": "The bailor did not make the required disclosure",
        "damage_to_bailee_arose_directly_from_fault": "Damage to the bailee arose directly from the fault",
    }, all_("disclosure_required_under_90_1", "bailor_did_not_make_required_disclosure", "damage_to_bailee_arose_directly_from_fault"),
        "The subsection addresses bailor responsibility for damage to the bailee arising directly from the fault.",
        "The underlying disclosure duty, direct connection and damage must be separately assessed."),
    "90(3)": rule("90(3)", "Fault in goods bailed for hire", {
        "goods_bailed_for_hire": "The goods were bailed for hire",
        "damage_from_fault_in_bailed_goods": "Damage arose from a fault in the bailed goods",
    }, all_("goods_bailed_for_hire", "damage_from_fault_in_bailed_goods"),
        "The subsection addresses bailor responsibility for the damage whether or not the bailor knew of the fault.",
        "Read subsection (3) with subsections (1)–(2); whether and how their conditions qualify this subsection requires legal review. No knowledge is assumed."),
    "90(4)": rule("90(4)", "Practicable inspection upon delivery", {
        "goods_delivered_to_bailee": "The goods were delivered to the bailee",
        "inspection_upon_delivery_practicable": "Inspection of the goods upon delivery is practicable",
    }, all_("goods_delivered_to_bailee", "inspection_upon_delivery_practicable"),
        "The subsection addresses inspection by the bailee, to protect the bailee's interests, whenever practicable.",
        "Practicability and consequences of any failure require review."),
    "91": rule("91", "Bailee's standard of care", {
        "goods_bailed_to_bailee": "Goods were bailed to the bailee",
    }, "goods_bailed_to_bailee", "The provision addresses care comparable to an ordinarily prudent person caring for their own goods of the same bulk, quantity and value in similar circumstances.",
        "The checklist does not decide the standard on the facts or whether it was met."),
    "92": rule("92", "Bailee loss and required care", {
        "loss_destruction_or_deterioration_of_bailed_goods": "The bailed goods suffered loss, destruction or deterioration",
        "bailee_took_care_required_by_91": "The bailee took the care required under section 91",
        "no_special_contract": "There is no special contract",
    }, all_("loss_destruction_or_deterioration_of_bailed_goods", "bailee_took_care_required_by_91", "no_special_contract"),
        "The provision addresses non-responsibility for that loss, destruction or deterioration in the absence of a special contract.",
        "Neither the applicable care nor absence of a special contract is inferred; other grounds require review."),
    "93": rule("93", "Act inconsistent with bailment conditions", {
        "contract_of_bailment": "There is a contract of bailment",
        "bailee_acted_inconsistently_with_bailment_conditions": "The bailee acted concerning the goods inconsistently with the conditions of bailment",
    }, all_("contract_of_bailment", "bailee_acted_inconsistently_with_bailment_conditions"),
        "The provision addresses the contract being voidable at the bailor's option.", "It does not infer election or effective termination."),
    "94": rule("94", "Use contrary to bailment conditions", {
        "bailee_used_goods_contrary_to_bailment_conditions": "The bailee used the bailed goods contrary to the conditions of bailment",
        "damage_to_goods_arose_from_or_during_use": "Damage to the goods arose from or during that use",
    }, all_("bailee_used_goods_contrary_to_bailment_conditions", "damage_to_goods_arose_from_or_during_use"),
        "The provision addresses compensation of the bailor for damage to goods arising from or during that use.", "Use, damage and the relevant relationship require review."),
    "95(1)": rule("95(1)", "Mixture with consent", {
        "bailee_mixed_bailor_goods_with_own_goods": "The bailee mixed the bailor's goods with their own goods",
        "bailor_consented_to_mixture": "The bailor consented to the mixture",
    }, all_("bailee_mixed_bailor_goods_with_own_goods", "bailor_consented_to_mixture"),
        "The subsection addresses each party's interest in the goods produced in proportion to their respective shares.", "It does not calculate shares."),
    "95(2)": rule("95(2)", "Separable mixture without consent", {
        "bailee_mixed_bailor_goods_with_own_goods": "The bailee mixed the bailor's goods with their own goods",
        "mixture_without_bailor_consent": "The mixture was without the bailor's consent",
        "goods_in_mixture_can_be_separated_or_divided": "The goods in the mixture can be separated or divided",
    }, all_("bailee_mixed_bailor_goods_with_own_goods", "mixture_without_bailor_consent", "goods_in_mixture_can_be_separated_or_divided"),
        "The subsection addresses property in the respective goods remaining in the parties individually.", "Section 95(3) addresses separation expenses and damage; no consent or separability is inferred."),
    "95(3)": rule("95(3)", "Expenses and damage for separable mixture", {
        "mixture_under_95_2": "The bailee mixed the goods without consent under section 95(2), including its separability condition",
        "separation_or_division_expenses": "Expenses of separation or division were incurred",
        "damage_arose_from_mixture": "Damage arose from the mixture",
    }, "mixture_under_95_2",
        "The subsection addresses the bailee bearing the expenses of separation or division and any damage arising from the mixture.",
        "The source does not expressly require expenses to have already been incurred before raising the issue. The optional expense branch concerns incurred expenses only and does not decide a prospective obligation. Assess the underlying conditions, expenses, damage and causation separately; this does not calculate an award."),
    "95(4)": rule("95(4)", "Inseparable mixture without consent", {
        "bailee_mixed_bailor_goods_with_own_goods": "The bailee mixed the bailor's goods with their own goods",
        "mixture_without_bailor_consent": "The mixture was without the bailor's consent",
        "cannot_separate_bailed_goods_and_deliver_them_back": "It is not possible to separate the bailed goods from the other goods and deliver them back",
    }, all_("bailee_mixed_bailor_goods_with_own_goods", "mixture_without_bailor_consent", "cannot_separate_bailed_goods_and_deliver_them_back"),
        "The subsection addresses compensation to the bailor for loss of the goods.", "Consent, separation, return and loss require factual review."),
    "96": rule("96", "Necessary expenses in unremunerated bailment", {
        "conditions_require_goods_kept_or_carried": "The bailment conditions require the goods to be kept or carried",
        "conditions_require_bailee_work_on_goods_for_bailor": "The bailment conditions require the bailee to work on the goods for the bailor",
        "bailee_to_receive_no_remuneration": "The bailee is to receive no remuneration",
        "bailee_incurred_necessary_expenses_for_bailment": "The bailee incurred necessary expenses for the bailment",
    }, all_(any_("conditions_require_goods_kept_or_carried", "conditions_require_bailee_work_on_goods_for_bailor"), "bailee_to_receive_no_remuneration", "bailee_incurred_necessary_expenses_for_bailment"),
        "The provision addresses repayment by the bailor of the necessary expenses incurred.", "The checklist applies the no-remuneration requirement to both stated activity alternatives; the structure of the source and that construction require legal review. Necessity, remuneration and amount are not determined."),
    "97": rule("97", "Return of bailed goods", {
        "goods_bailed_to_bailee": "Goods were bailed to the bailee",
        "bailment_time_expired": "The time for which the goods were bailed expired",
        "bailment_purpose_expired": "The purpose for which the goods were bailed expired",
    }, all_("goods_bailed_to_bailee", any_("bailment_time_expired", "bailment_purpose_expired")),
        "The provision addresses return or delivery according to the bailor's directions, without demand, when the time or purpose expires.",
        "Directions, expiry and any applicable lien or other law require review."),
    "98": rule("98", "Failure to return goods at proper time", {
        "goods_not_returned_delivered_or_tendered_at_proper_time": "Goods were not returned, delivered or tendered at the proper time",
        "failure_due_to_bailee_fault": "That failure was due to the bailee's fault",
        "goods_suffered_loss_destruction_or_deterioration_from_that_time": "The goods suffered loss, destruction or deterioration from that time",
    }, all_("goods_not_returned_delivered_or_tendered_at_proper_time", "failure_due_to_bailee_fault", "goods_suffered_loss_destruction_or_deterioration_from_that_time"),
        "The provision addresses the bailee's responsibility to the bailor for such loss, destruction or deterioration from that time.",
        "Fault, timing, loss and any defenses require review."),
    "99": rule("99", "Termination of gratuitous bailment", {
        "gratuitous_bailment": "The bailment is gratuitous",
        "bailed_goods_returned": "The bailed goods were returned",
        "bailment_time_expired": "The time of bailment expired",
        "parties_agreed_to_termination": "The parties agreed to termination",
        "bailment_subject_destroyed": "The bailment's subject matter was destroyed",
        "bailor_or_bailee_died": "The bailor or bailee died",
    }, all_("gratuitous_bailment", any_("bailed_goods_returned", "bailment_time_expired", "parties_agreed_to_termination", "bailment_subject_destroyed", "bailor_or_bailee_died")),
        "The provision lists circumstances in which a gratuitous bailment terminates.", "The model does not determine whether any triggering event occurred or its effects."),
    "100": rule("100", "Increase or profit from bailed goods", {
        "increase_or_profit_accrued_from_bailed_goods": "An increase or profit accrued from the bailed goods",
        "no_contract_to_contrary": "There is no contract to the contrary",
    }, all_("increase_or_profit_accrued_from_bailed_goods", "no_contract_to_contrary"),
        "The provision addresses delivery of the increase or profit to the bailor or according to the bailor's directions, absent a contrary contract.",
        "Neither accrual nor absence of contrary terms is inferred."),
    "101": rule("101", "Loss from bailor's lack of entitlement", {
        "bailor_not_entitled_to_make_bailment": "The bailor was not entitled to make the bailment",
        "bailor_not_entitled_to_receive_back_goods": "The bailor was not entitled to receive the goods back",
        "bailor_not_entitled_to_give_directions": "The bailor was not entitled to give directions in respect of the goods",
        "bailee_sustained_loss_due_to_lack_of_entitlement": "The bailee sustained loss in relation to the bailor's lack of entitlement",
    }, all_(any_("bailor_not_entitled_to_make_bailment", "bailor_not_entitled_to_receive_back_goods", "bailor_not_entitled_to_give_directions"), "bailee_sustained_loss_due_to_lack_of_entitlement"),
        "The provision addresses the bailor's responsibility for loss sustained by the bailee in the stated circumstances.",
        "The required connection, entitlement and loss require review; no amount is calculated."),
    "102": rule("102", "Delivery to one joint owner", {
        "several_joint_owners_bailed_goods": "Several joint owners of the goods bailed them",
        "no_agreement_to_contrary": "There is no agreement to the contrary",
    }, all_("several_joint_owners_bailed_goods", "no_agreement_to_contrary"),
        "The provision addresses delivery to one joint owner or according to that owner's directions without the other owners' consent.",
        "The model does not infer ownership or absence of a contrary agreement."),
    "103": rule("103", "Good-faith redelivery to bailor without title", {
        "bailor_has_no_title_to_goods": "The bailor has no title to the goods",
        "bailee_delivered_goods_back_to_bailor_or_per_directions": "The bailee delivered goods back to the bailor or according to the bailor's directions",
        "bailee_acted_in_good_faith": "The bailee acted in good faith",
    }, all_("bailor_has_no_title_to_goods", "bailee_delivered_goods_back_to_bailor_or_per_directions", "bailee_acted_in_good_faith"),
        "The provision addresses the bailee not being responsible to the owner for that delivery.", "Title and good faith are not inferred; other obligations or claims require review."),
    "104": rule("104", "Third person's claim to bailed goods", {
        "person_other_than_bailor_claims_bailed_goods": "A person other than the bailor claims the bailed goods",
    }, "person_other_than_bailor_claims_bailed_goods", "The provision addresses an application to court to stop delivery to the bailor and decide title.",
        "The model does not adjudicate title or grant a court order."),
    "105(1)": rule("105(1)", "Finder's voluntary trouble and expense", {
        "finder_voluntarily_incurred_trouble_or_expense": "The finder voluntarily incurred trouble or expense",
        "trouble_or_expense_to_preserve_goods_and_find_owner": "The trouble or expense was to preserve the goods and find the owner",
    }, all_("finder_voluntarily_incurred_trouble_or_expense", "trouble_or_expense_to_preserve_goods_and_find_owner"),
        "The subsection addresses the absence of a right to sue the owner for compensation for such voluntary trouble and expense.",
        "The source refers to trouble and expense incurred to preserve the goods and find the owner. This checklist uses a combined assertion and does not decide whether 'and' requires both kinds of outlay or both purposes in every case. The wording and separate reward provisions in subsections (2)–(3) require review."),
    "105(2)": rule("105(2)", "Retention pending compensation where reward offered", {
        "owner_offered_specific_reward_for_return_of_lost_goods": "The owner offered a specific reward for return of the lost goods",
        "finder_has_not_received_compensation": "The finder has not received the compensation",
    }, all_("owner_offered_specific_reward_for_return_of_lost_goods", "finder_has_not_received_compensation"),
        "The subsection addresses the finder's retention of the goods until receiving the compensation.",
        "The 2023 source uses 'compensation' here but 'reward' in subsection (3); their relationship and any entitlement require interpretation."),
    "105(3)": rule("105(3)", "Finder's action for reward and retention", {
        "owner_offered_specific_reward_for_return_of_lost_goods": "The owner offered a specific reward for return of the lost goods",
    }, "owner_offered_specific_reward_for_return_of_lost_goods", "The subsection addresses the finder's ability to sue for the reward and retain the goods until receiving it.",
        "Whether the offer's conditions are satisfied and its relationship with subsection (2) require review."),
    "106": rule("106", "Finder's sale of goods", {
        "goods_found_are_commonly_subject_of_sale": "The found goods are commonly the subject of sale",
        "owner_cannot_be_found_with_reasonable_diligence": "The owner cannot be found with reasonable diligence",
        "owner_refused_lawful_charges_upon_demand": "The owner refused upon demand to pay the finder's lawful charges",
        "goods_in_danger_of_perishing": "The goods are in danger of perishing",
        "goods_in_danger_of_losing_greater_part_of_value": "The goods are in danger of losing the greater part of their value",
        "lawful_finder_charges_amount_to_two_thirds_of_value": "The finder's lawful charges amount to two-thirds of the value of the goods",
    }, all_("goods_found_are_commonly_subject_of_sale", any_("owner_cannot_be_found_with_reasonable_diligence", "owner_refused_lawful_charges_upon_demand"), any_("goods_in_danger_of_perishing", "goods_in_danger_of_losing_greater_part_of_value", "lawful_finder_charges_amount_to_two_thirds_of_value")),
        "The provision addresses when a finder may sell the goods in the specified circumstances.",
        "The model treats the common-sale qualification as applying to both owner alternatives; verify the source wording and construction. No value, demand or sale entitlement is determined."),
}

# These optional indicators do not exhaust the subsection's prospective scope.
RULES["95(3)"]["branches"] = [
    {"id": "incurred_separation_expenses",
     "condition": all_("mixture_under_95_2", "separation_or_division_expenses"),
     "source_effect_if_applicable": "The subsection addresses the bailee bearing expenses of separation or division; this branch concerns expenses asserted to have been incurred."},
    {"id": "damage",
     "condition": all_("mixture_under_95_2", "damage_arose_from_mixture"),
     "source_effect_if_applicable": "The subsection addresses the bailee bearing damage arising from the mixture."},
]
