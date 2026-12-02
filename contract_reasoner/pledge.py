"""Unreviewed, partial checklists for Cap. 284 sections 107–116 (2023)."""
from .communication import all_, any_, rule

RULES = {
    "107": rule("107", "Bailee's lien for service involving labour or skill", {
        "goods_bailed_to_bailee": "The goods were bailed to the bailee",
        "bailee_rendered_service_involving_labour_or_skill_on_goods": "The bailee rendered a service involving labour or skill in respect of the goods",
        "service_in_accordance_with_purpose_of_bailment": "The service was in accordance with the purpose of the bailment",
        "remuneration_due_for_service_not_received": "Remuneration due for the service on the goods has not been received",
        "no_contract_to_contrary": "There is no contract to the contrary",
    }, all_("goods_bailed_to_bailee", "bailee_rendered_service_involving_labour_or_skill_on_goods", "service_in_accordance_with_purpose_of_bailment", "remuneration_due_for_service_not_received", "no_contract_to_contrary"),
        "The provision addresses retaining the goods until the remuneration due for services on them is received.",
        "No lien, amount owed or absence of a contrary contract is inferred; other law and competing claims require review."),
    "108(1)": rule("108(1)", "General lien for specified persons", {
        "person_in_specified_class_or_authorised_by_law": "The person is a banker, broker, warehouse keeper, advocate, insurance broker or other person authorised by law",
        "goods_bailed_to_person": "Goods were bailed to that person",
        "retention_as_security_for_general_balance_of_account": "Retention is as security for a general balance of account",
        "no_contract_to_contrary": "There is no contract to the contrary",
    }, all_("person_in_specified_class_or_authorised_by_law", "goods_bailed_to_person", "retention_as_security_for_general_balance_of_account", "no_contract_to_contrary"),
        "The subsection addresses retention of bailed goods as security for a general balance of account by the listed or legally authorised persons.",
        "The person's status, any contrary contract and competing rights require review."),
    "108(2)": rule("108(2)", "Retention by other persons", {
        "person_not_in_class_mentioned_in_108_1": "The person is not in the class mentioned in section 108(1)",
        "goods_bailed_to_person": "Goods were bailed to that person",
        "retention_as_security_for_balance_due": "Retention is as security for a balance due",
        "no_express_contract_for_retention": "There is no express contract to that effect",
    }, all_("person_not_in_class_mentioned_in_108_1", "goods_bailed_to_person", "retention_as_security_for_balance_due", "no_express_contract_for_retention"),
        "The subsection addresses the restriction on retention as security for a balance due unless an express contract provides for it.",
        "An express contract is not presumed absent; this does not resolve particular liens or other law."),
    "109(a)": rule("109(a)", "Retention for debt or performance", {
        "goods_pledged_to_pledgee": "The goods were pledged to the pledgee",
        "retention_for_payment_of_debt": "Retention is for payment of a debt",
        "retention_for_performance_of_promise": "Retention is for performance of a promise",
    }, all_("goods_pledged_to_pledgee", any_("retention_for_payment_of_debt", "retention_for_performance_of_promise")),
        "The paragraph addresses retention of pledged goods for payment of a debt or performance of a promise.",
        "Section 109's introduction and joined 'and' structure require legal review; separate paragraph checks do not decide whether the listed matters operate independently. Section 110 also requires review. This checklist does not establish an enforceable lien."),
    "109(b)": rule("109(b)", "Retention for interest on debt", {
        "goods_pledged_to_pledgee": "The goods were pledged to the pledgee",
        "retention_for_interest_on_debt": "Retention is for interest on the debt",
    }, all_("goods_pledged_to_pledgee", "retention_for_interest_on_debt"),
        "The paragraph addresses retention of pledged goods for interest on the debt.", "Section 109's introduction and joined 'and' structure require legal review; separate paragraph checks do not decide whether the listed matters operate independently. Existence and extent of any interest and section 110 require review."),
    "109(c)": rule("109(c)", "Retention for necessary pledge expenses", {
        "goods_pledged_to_pledgee": "The goods were pledged to the pledgee",
        "pledgee_incurred_necessary_possession_or_preservation_expenses": "The pledgee incurred necessary expenses for possession or preservation of the pledged goods",
        "retention_for_those_expenses": "Retention is for those expenses",
    }, all_("goods_pledged_to_pledgee", "pledgee_incurred_necessary_possession_or_preservation_expenses", "retention_for_those_expenses"),
        "The paragraph addresses retention for necessary expenses of possession or preservation incurred by the pledgee.",
        "Section 109's introduction and joined 'and' structure require legal review; separate paragraph checks do not decide whether the listed matters operate independently. Necessity and amount are not determined; section 111 separately addresses extraordinary expenses."),
    "110(1)": rule("110(1)", "Retention outside pledge purpose", {
        "goods_pledged_to_pledgee": "The goods were pledged to the pledgee",
        "retention_not_for_purpose_of_pledge": "Retention is not for the purpose for which the goods were pledged",
        "no_contract_to_allow_that_retention": "There is no contract allowing that retention",
    }, all_("goods_pledged_to_pledgee", "retention_not_for_purpose_of_pledge", "no_contract_to_allow_that_retention"),
        "The subsection addresses the restriction on retention outside the pledge purpose in the absence of a contract to that effect.",
        "Subsection 110(2) provides a presumption for subsequent advances absent anything to the contrary; this program does not automatically infer facts across rules."),
    "110(2)": rule("110(2)", "Presumption for subsequent advances", {
        "pledgee_made_subsequent_advances": "The pledgee made subsequent advances",
        "nothing_to_contrary": "There is nothing to the contrary",
    }, all_("pledgee_made_subsequent_advances", "nothing_to_contrary"),
        "The subsection addresses a presumption of a contract referred to in section 110(1) regarding subsequent advances.",
        "Whether anything is contrary and the effect of the presumption require review; no contract is automatically inferred in other checklists."),
    "111": rule("111", "Extraordinary preservation expenses", {
        "pledgee_incurred_extraordinary_expenses_for_preservation": "The pledgee incurred extraordinary expenses for preservation of pledged goods",
    }, "pledgee_incurred_extraordinary_expenses_for_preservation", "The 2023 provision states that the pledgee is not entitled to receive those expenses from the pledgor.",
        "This negative wording is deliberately preserved, not corrected to a different rule. Verify the authoritative text, applicable amendments, interpretation and interaction with section 109(c)."),
    "112(1)(a)": rule("112(1)(a)", "Suit and collateral retention on default", {
        "pledged_goods_secure_debt_or_promise": "The pledged goods secure a debt or promise",
        "pledgor_defaulted_at_stipulated_time": "The pledgor defaulted in payment of the debt or performance of the promise within the stipulated time",
    }, all_("pledged_goods_secure_debt_or_promise", "pledgor_defaulted_at_stipulated_time"),
        "The paragraph addresses a pledgee bringing suit on the debt or promise and retaining the pledged goods as collateral security.",
        "The pledge, default and scope of the remedy must be verified."),
    "112(1)(b)": rule("112(1)(b)", "Sale of pledged goods on default", {
        "pledged_goods_secure_debt_or_promise": "The pledged goods secure a debt or promise",
        "pledgor_defaulted_at_stipulated_time": "The pledgor defaulted in payment of the debt or performance of the promise within the stipulated time",
        "pledgee_gave_pledgor_reasonable_notice_of_sale": "The pledgee gave the pledgor reasonable notice of sale",
    }, all_("pledged_goods_secure_debt_or_promise", "pledgor_defaulted_at_stipulated_time", "pledgee_gave_pledgor_reasonable_notice_of_sale"),
        "The paragraph addresses sale of pledged goods on giving the pledgor reasonable notice of sale.",
        "Reasonableness, timing, any other sale requirements and the pledgor's redemption right under section 113 require independent review."),
    "112(2)": rule("112(2)", "Sale proceeds below or above amount due", {
        "sale_undertaken_in_accordance_with_112_1_b": "The sale was undertaken in accordance with section 112(1)(b)",
        "proceeds_less_than_amount_due": "The proceeds are less than the amount due in respect of the debt or promise",
        "proceeds_greater_than_amount_due": "The proceeds are greater than the amount due in respect of the debt or promise",
    }, all_("sale_undertaken_in_accordance_with_112_1_b", any_("proceeds_less_than_amount_due", "proceeds_greater_than_amount_due")),
        "The subsection states that the pledgor is not liable for the balance when proceeds are less, and requires the pledgee to pay the pledgor the surplus when proceeds are greater.",
        "The negative wording on a shortfall is preserved as written in the 2023 source, not replaced with a different rule. Verify authoritative text, amendments, interpretation, amount due and sale compliance; equal proceeds are outside this checklist."),
    "113(1)": rule("113(1)", "Redemption after default and before actual sale", {
        "time_stipulated_for_pledged_debt_or_promise": "Time was stipulated for payment of the debt or performance of the promise for which the pledge was made",
        "pledgor_defaulted_at_stipulated_time": "The pledgor defaulted in payment or performance at the stipulated time",
        "redemption_is_after_default": "The proposed redemption is after default",
        "actual_sale_has_not_occurred": "The actual sale of the goods has not occurred",
    }, all_("time_stipulated_for_pledged_debt_or_promise", "pledgor_defaulted_at_stipulated_time", "redemption_is_after_default", "actual_sale_has_not_occurred"),
        "The subsection addresses redemption after default and before actual sale.", "Section 113(2) addresses expenses arising from the default; sale timing and any other applicable conditions require review."),
    "113(2)": rule("113(2)", "Expenses of default on redemption", {
        "goods_redeemed_under_113_1": "The goods were redeemed under section 113(1)",
        "expenses_arose_from_stipulated_time_default": "Expenses arose from the default in payment or performance at the stipulated time",
    }, all_("goods_redeemed_under_113_1", "expenses_arose_from_stipulated_time_default"),
        "The subsection addresses the pledgor paying expenses arising from that default on redemption.", "The model does not establish redemption, causation or the amount."),
    "114(1)": rule("114(1)", "Pledge by mercantile agent", {
        "person_is_mercantile_agent": "The person is a mercantile agent",
        "agent_possesses_goods_or_title_documents_with_owner_consent": "The agent possesses goods or their title documents with the owner's consent",
        "agent_made_pledge_in_ordinary_course_of_mercantile_agent_business": "The agent made the pledge while acting in the ordinary course of a mercantile agent's business",
    }, all_("person_is_mercantile_agent", "agent_possesses_goods_or_title_documents_with_owner_consent", "agent_made_pledge_in_ordinary_course_of_mercantile_agent_business"),
        "The subsection addresses validity of the pledge as if the owner expressly authorised it.",
        "Section 114(2) states how a pledgee is to be taken to act for a pledge under subsection (1); this checklist does not independently establish valid title or consent."),
    "114(2)": rule("114(2)", "Pledgee treated as acting in good faith", {
        "pledge_made_under_114_1": "A pledge was made under section 114(1)",
    }, "pledge_made_under_114_1", "The subsection states that the pledgee shall be taken to act in good faith and to have no notice at the time of the pledge that the agent lacked authority to pledge.",
        "The 2023 source's deeming wording is preserved; the checklist does not make independent findings about actual knowledge, notice, good faith or title."),
    "114(3)": rule("114(3)", "Pledge of title documents", {
        "mercantile_agent_validly_pledged_title_documents": "The mercantile agent validly pledged documents of title to goods",
    }, "mercantile_agent_validly_pledged_title_documents", "The subsection addresses deeming that pledge to be a pledge of the goods.",
        "Validity of the pledge and identification of documents are not inferred."),
    "114(4)": rule("114(4)", "Possession under unrescinded voidable contract", {
        "pledgor_obtained_possession_of_pledged_goods_under_contract_voidable_under_15_1": "The pledgor obtained possession of the pledged goods under a contract voidable under section 15(1)",
        "statutory_other_goods_reference_applies": "The statutory reference to 'other goods' applies to the goods in the circumstances, subject to legal interpretation",
        "contract_not_rescinded_at_time_of_pledge": "The contract was not rescinded at the time of the pledge",
        "pledgee_acted_in_good_faith": "The pledgee acted in good faith",
        "pledgee_without_notice_of_defect_in_pledgor_title": "The pledgee had no notice of the defect in the pledgor's title",
    }, all_("pledgor_obtained_possession_of_pledged_goods_under_contract_voidable_under_15_1", "statutory_other_goods_reference_applies", "contract_not_rescinded_at_time_of_pledge", "pledgee_acted_in_good_faith", "pledgee_without_notice_of_defect_in_pledgor_title"),
        "The subsection addresses acquisition of good title by the pledgee under the stated circumstances.",
        "The 2023 text refers to 'other goods'; the meaning of that phrase and its application are a user assertion requiring legal review, not an automatically resolved condition. The cross-reference, rescission, good faith and notice also require review and are not inferred."),
    "115": rule("115", "Pledge of limited interest", {
        "person_pledged_goods_in_which_person_has_limited_interest": "The person pledged goods in which they have a limited interest",
    }, "person_pledged_goods_in_which_person_has_limited_interest", "The provision addresses validity of the pledge to the extent of that interest.",
        "The 2023 web transcription contains apparent typographical errors in this section; verify authoritative text. The existence and scope of the interest and effect on third parties require review."),
    "116(1)": rule("116(1)", "Bailee's remedies against third person", {
        "third_person_wrongfully_deprived_bailee_of_use": "A third person wrongfully deprived the bailee of use of bailed goods",
        "third_person_wrongfully_deprived_bailee_of_possession": "A third person wrongfully deprived the bailee of possession of bailed goods",
        "third_person_damaged_bailed_goods": "A third person damaged the bailed goods",
        "statutory_damage_branch_applies": "The damage falls within section 116(1), under an independently assessed interpretation of the statutory wording",
    }, any_("third_person_wrongfully_deprived_bailee_of_use", "third_person_wrongfully_deprived_bailee_of_possession", all_("third_person_damaged_bailed_goods", "statutory_damage_branch_applies")),
        "The subsection addresses the bailee using remedies the owner could have used if the bailment had not been made.",
        "Whether the word 'wrongfully' also qualifies the damage alternative requires legal interpretation. The damage-branch applicability assertion does not resolve that question; wrongfulness, damage and available owner remedies are not decided."),
    "116(2)": rule("116(2)", "Suit by bailor or bailee", {
        "deprivation_or_damage_under_116_1": "There was deprivation or damage by a third person under section 116(1)",
        "claimant_is_bailor_or_bailee": "The claimant is the bailor or bailee",
    }, all_("deprivation_or_damage_under_116_1", "claimant_is_bailor_or_bailee"),
        "The subsection addresses the bailor or bailee bringing suit against the third person for deprivation or damage.",
        "The underlying events, standing and applicable procedures require review."),
    "116(3)": rule("116(3)", "Allocation of relief or compensation", {
        "relief_or_compensation_obtained_in_suit_under_116_2": "Relief or compensation was obtained in a suit under section 116(2)",
    }, "relief_or_compensation_obtained_in_suit_under_116_2", "The subsection addresses dealing with relief or compensation between bailor and bailee according to their respective interests.",
        "The model does not determine their interests or calculate distribution."),
}

# Both strict comparisons cannot be true for the same sale and amount due.
RULES["112(2)"]["conflicts"] = [["proceeds_less_than_amount_due", "proceeds_greater_than_amount_due"]]

# Each branch is a separately identified conditional issue, not an outcome.
RULES["112(2)"]["branches"] = [
    {"id": "shortfall",
     "condition": all_("sale_undertaken_in_accordance_with_112_1_b", "proceeds_less_than_amount_due"),
     "source_effect_if_applicable": "The 2023 text states the pledgor is not liable for the balance when proceeds are less than the amount due."},
    {"id": "surplus",
     "condition": all_("sale_undertaken_in_accordance_with_112_1_b", "proceeds_greater_than_amount_due"),
     "source_effect_if_applicable": "The 2023 text states the pledgee shall pay the surplus to the pledgor when proceeds are greater than the amount due."},
]
