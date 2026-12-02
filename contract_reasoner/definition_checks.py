"""Unreviewed checks for specified definition clauses in Cap. 284 (2023).

Identifiers are scoped to a named definition and its Act section; they are
not numbered subsections. User assertions and matches are not legal findings.
"""
from copy import deepcopy

from .communication import all_, any_
from .reasoning import evaluate_condition
from .statute import ACT_2023


CHECKS = {
    "misrepresentation(a)": {
        "term": "misrepresentation", "clause": "a", "section": "1",
        "description": "First form of misrepresentation under the section 1 definition",
        "elements": {
            "positive_assertion_unwarranted_by_makers_information": "A positive assertion was made in a manner unwarranted by the maker's information",
            "assertion_not_true": "An assertion is not true",
            "maker_believes_untrue_assertion_to_be_true": "The maker believes the untrue assertion to be true",
        },
        "condition": any_("positive_assertion_unwarranted_by_makers_information", all_("assertion_not_true", "maker_believes_untrue_assertion_to_be_true")),
        "possible_consequence": "The definition includes the stated forms of assertion.",
        "limitations": "The source's 'or' wording is represented as two alternatives; this potentially unusual formulation and its legal interpretation require qualified review. The first is not silently narrowed by adding falsity or belief requirements from the second. Section 15 addresses consequences separately.",
    },
    "misrepresentation(b)": {
        "term": "misrepresentation", "clause": "b", "section": "1",
        "description": "Non-deceptive breach of duty in the definition of misrepresentation",
        "elements": {
            "breach_of_duty": "There was a breach of duty",
            "no_intent_to_deceive": "There was no intent to deceive",
            "advantage_gained_by_misleading": "The breach gained an advantage for the person committing it or someone claiming under them by misleading another person",
            "another_person_misled": "Another person was misled",
            "prejudice_from_misleading": "The misleading was to the prejudice of the person misled or someone claiming under them",
        },
        "condition": all_("breach_of_duty", "no_intent_to_deceive", "advantage_gained_by_misleading", "another_person_misled", "prejudice_from_misleading"),
        "possible_consequence": "The definition includes the stated non-deceptive breach of duty gaining an advantage by misleading another to their prejudice or that of someone claiming under them.",
        "limitations": "Duty, intent, advantage, misleading and prejudice require proof and interpretation. The program does not infer any from missing facts.",
    },
    "misrepresentation(c)": {
        "term": "misrepresentation", "clause": "c", "section": "1",
        "description": "Inducing a mistake about the substance of an agreement's subject",
        "elements": {
            "party_to_agreement_mistaken_as_to_substance_of_subject": "A party to an agreement made a mistake about the substance of its subject",
            "conduct_caused_party_to_make_mistake": "Conduct caused that party to make the mistake",
        },
        "condition": all_("party_to_agreement_mistaken_as_to_substance_of_subject", "conduct_caused_party_to_make_mistake"),
        "possible_consequence": "The definition includes causing such a mistake, however innocently.",
        "limitations": "Innocence is not a required fact: the source says 'however innocently'. Causation, substance and consequences require independent legal review.",
    },
}


# Section 1 term identifiers are separate from statutory subsection identifiers.
# These do not automatically establish facts for other section checklists.
def _term(term, elements, condition, limitations, section="1"):
    return {"term": term, "section": section, "description": f"Section {section} definition of {term}",
            "elements": elements, "condition": condition,
            "possible_consequence": "The asserted facts raise the named definition for review, not a legal finding.",
            "limitations": limitations}


CHECKS.update({
    "s1:acceptance": _term("acceptance", {
        "assent_to_offer": "An assent to an offer was made",
        "assent_by_person_to_whom_offer_was_made": "The assent was made by the person to whom the offer was made",
    }, all_("assent_to_offer", "assent_by_person_to_whom_offer_was_made"),
        "Whether an offer and assent exist, communication and timing must be independently reviewed under Part II."),
    "s1:agreement": _term("agreement", {
        "promise_or_set_of_promises_forming_consideration_for_each_other": "There is a promise or set of promises forming consideration for each other",
    }, "promise_or_set_of_promises_forming_consideration_for_each_other",
        "This deliberately composite assertion does not decide the relationship between a single promise and consideration; verify the text and interpretation."),
    "s1:coercion": _term("coercion", {
        "commission_of_act_forbidden_under_any_law": "An act forbidden under any law was committed",
        "threat_to_commit_act_forbidden_under_any_law": "There was a threat to commit an act forbidden under any law",
        "unlawful_detention_of_property": "Property was unlawfully detained",
        "threat_to_detain_property": "There was a threat to detain property",
        "conduct_to_prejudice_of_any_person": "The conduct was to the prejudice of a person",
        "intention_to_cause_person_to_enter_agreement": "There was an intention to cause a person to enter an agreement",
    }, all_(any_("commission_of_act_forbidden_under_any_law", "threat_to_commit_act_forbidden_under_any_law", "unlawful_detention_of_property", "threat_to_detain_property"), "conduct_to_prejudice_of_any_person", "intention_to_cause_person_to_enter_agreement"),
        "The person prejudiced need not be assumed to be the person intended to enter the agreement. The source's structure and whether 'unlawful' qualifies the threatened detention require legal review; no such qualifier is added here. Section 15 addresses consequences separately."),
    "s1:consent": _term("consent", {
        "agreement_of_two_or_more_persons": "Two or more persons agreed",
        "agreement_obtained_freely": "Their agreement was obtained freely",
        "agreement_upon_same_thing": "They agreed upon the same thing",
        "agreement_in_same_sense": "They agreed in the same sense",
    }, all_("agreement_of_two_or_more_persons", "agreement_obtained_freely", "agreement_upon_same_thing", "agreement_in_same_sense"),
        "This does not infer free consent or resolve section 12 and related grounds; verify factual and legal context."),
    "s1:consideration": _term("consideration", {
        "right_interest_profit_or_benefit_accrues_to_one_party": "A right, interest, profit or benefit accrues to one party",
        "forbearance_detriment_loss_or_responsibility_by_other_party": "The other party gives, suffers or undertakes forbearance, detriment, loss or responsibility",
    }, any_("right_interest_profit_or_benefit_accrues_to_one_party", "forbearance_detriment_loss_or_responsibility_by_other_party"),
        "These are composite assertions reflecting alternative branches, not an independent test of lawful or sufficient consideration. Read alongside the separate definition of consideration for a promise and section 19."),
    "s1:consideration_for_a_promise": _term("consideration for a promise", {
        "at_promisors_desire": "The act, abstinence or promise is at the promisor's desire",
        "actor_is_promisee_or_other_person": "The actor is the promisee or another person",
        "actor_does_something": "The actor does something",
        "actor_abstains_from_doing_something": "The actor abstains from doing something",
        "actor_promises_to_do_something": "The actor promises to do something",
        "actor_promises_to_abstain_from_doing_something": "The actor promises to abstain from doing something",
    }, all_("at_promisors_desire", "actor_is_promisee_or_other_person", any_("actor_does_something", "actor_abstains_from_doing_something", "actor_promises_to_do_something", "actor_promises_to_abstain_from_doing_something")),
        "Do not assume this establishes sufficiency or legality of consideration, contractual validity or timing."),
    "s1:contingent_contract": _term("contingent contract", {
        "contract_to_do_or_not_do_something": "There is a contract to do or not do something",
        "event_collateral_to_contract": "The event is collateral to the contract",
        "contract_conditioned_on_event_happening_or_not_happening": "The contract is conditioned on that event happening or not happening",
    }, all_("contract_to_do_or_not_do_something", "event_collateral_to_contract", "contract_conditioned_on_event_happening_or_not_happening"),
        "This does not decide enforceability or whether the event happened; see Part IV and verify the event's relationship to the contract."),
    "s1:contract": _term("contract", {
        "agreement_exists": "An agreement exists",
        "agreement_enforceable_by_law": "The agreement is enforceable by law",
    }, all_("agreement_exists", "agreement_enforceable_by_law"),
        "Enforceability is itself a legal assertion, not inferred. Section 9 and other law require separate assessment."),
    "s1:mercantile_agent": _term("mercantile agent", {
        "authority_in_ordinary_course_of_business": "The authority is held in the ordinary course of the person's business",
        "authority_to_sell_goods": "The person has authority to sell goods",
        "authority_to_consign_goods_for_sale": "The person has authority to consign goods for sale",
        "authority_to_buy_goods": "The person has authority to buy goods",
        "authority_to_raise_money_on_security_of_goods": "The person has authority to raise money on the security of goods",
    }, all_("authority_in_ordinary_course_of_business", any_("authority_to_sell_goods", "authority_to_consign_goods_for_sale", "authority_to_buy_goods", "authority_to_raise_money_on_security_of_goods")),
        "The nature of authority and its ordinary-course character are not inferred. Section 114 and other law have separate conditions."),
    "s1:offer": _term("offer", {
        "willingness_to_do_or_abstain": "A person is willing to do or abstain from doing something",
        "willingness_signified_to_another": "That willingness was signified to another person",
        "view_to_obtaining_assent": "It was signified with a view to obtaining that person's assent to the act or abstinence",
    }, all_("willingness_to_do_or_abstain", "willingness_signified_to_another", "view_to_obtaining_assent"),
        "The checklist does not decide the effect, communication, revocation or acceptance of an offer."),
    "s1:promise": _term("promise", {
        "offer_exists": "An offer exists",
        "offer_accepted": "That offer was accepted",
    }, all_("offer_exists", "offer_accepted"),
        "Offer and acceptance are asserted, not derived; their legal effect and Part II must be reviewed separately."),
    "s1:promisee": _term("promisee", {
        "person_accepts_offer": "The person accepts an offer",
    }, "person_accepts_offer", "The identity and legal effect of acceptance require independent review."),
    "s1:promisor": _term("promisor", {
        "person_makes_offer": "The person makes an offer",
    }, "person_makes_offer", "The identity and legal effect of the offer require independent review."),
    "s1:reciprocal_promises": _term("reciprocal promises", {
        "promises_form_consideration_or_part_of_consideration_for_each_other": "The promises form consideration or part of the consideration for each other",
    }, "promises_form_consideration_or_part_of_consideration_for_each_other",
        "This composite assertion does not establish lawful consideration or the effect of reciprocal promises; see the related provisions."),
    "s1:void_agreement": _term("void agreement", {
        "agreement_exists": "An agreement exists",
        "agreement_not_enforceable_by_law": "The agreement is not enforceable by law",
    }, all_("agreement_exists", "agreement_not_enforceable_by_law"),
        "Non-enforceability is asserted rather than inferred. A missing or disputed condition is not proof of enforceability."),
})


CHECKS.update({
    "s1:minister": _term("Minister", {
        "person_is_minister_responsible_for_justice": "The person is the Minister responsible for justice",
    }, "person_is_minister_responsible_for_justice",
        "Identity and ministerial responsibility must be verified for the relevant time and context; this model supplies no officeholder."),
    "s1:documents_of_title_to_goods": _term("documents of title to goods", {
        "document_is_bill_of_lading": "The document is a bill of lading",
        "document_is_dock_warrant": "The document is a dock warrant",
        "document_is_warehouse_keepers_certificate": "The document is a warehouse keeper's certificate",
        "document_is_warrant_or_order_for_delivery_of_goods": "The document is a warrant or order for delivery of goods",
        "other_document_used_in_ordinary_course_as_proof_of_possession_or_control": "Another document is used in the ordinary course of business as proof of possession or control of goods",
        "other_document_authorises_or_purports_to_authorise_possessor": "Another document authorises or purports to authorise its possessor, by endorsement or delivery, to transfer or receive the goods represented",
    }, any_("document_is_bill_of_lading", "document_is_dock_warrant", "document_is_warehouse_keepers_certificate", "document_is_warrant_or_order_for_delivery_of_goods", "other_document_used_in_ordinary_course_as_proof_of_possession_or_control", "other_document_authorises_or_purports_to_authorise_possessor"),
        "The definition is inclusive; no match does not rule out another document. The attachment of the ordinary-course qualification to the authorisation branch requires legal review. Document authenticity, rights and section 114 are separate issues."),
    "s1:voidable_contract_option": _term("voidable contract", {
        "agreement_enforceable_at_option_of_one_party": "The agreement is enforceable by law at the option of a party to the contract",
        "agreement_not_enforceable_at_option_of_other_party": "The agreement is not enforceable by law at the option of the other party",
    }, all_("agreement_enforceable_at_option_of_one_party", "agreement_not_enforceable_at_option_of_other_party"),
        "This is only an issue check for the option wording. The source also includes wording about a contract ceasing to be enforceable and becoming void; the connection and application are unresolved and need qualified review. No election, rescission or legal status is inferred."),
    "s67:creditor": _term("creditor", {
        "guarantee_given_to_person": "A guarantee is given to the person",
    }, "guarantee_given_to_person", "A guarantee and its recipient must be established separately; this does not establish any enforceable right.", section="67"),
    "s67:continuing_guarantee": _term("continuing guarantee", {
        "guarantee_exists": "A guarantee exists",
        "guarantee_extends_to_series_of_transactions": "The guarantee extends to a series of transactions",
    }, all_("guarantee_exists", "guarantee_extends_to_series_of_transactions"),
        "This does not determine the number or scope of transactions, continuing effect, revocation under section 71, or enforceability.", section="67"),
    "s67:contract_of_guarantee": _term("contract of guarantee", {
        "contract_exists": "A contract exists",
        "promise_to_perform_a_promise_on_third_party_default": "The contract is to perform a promise in case of default of a third party",
        "promise_to_discharge_third_party_liability_on_default": "The contract is to discharge the liability of a third party in case of that party's default",
    }, all_("contract_exists", any_("promise_to_perform_a_promise_on_third_party_default", "promise_to_discharge_third_party_liability_on_default")),
        "Section 67 says the contract may be oral or written; section 9(6) separately requires guarantees and indemnities to be in writing. Their relationship and consequences require review. No actual default or enforceability is inferred.", section="67"),
    "s67:contract_of_indemnity": _term("contract of indemnity", {
        "contract_exists": "A contract exists",
        "promise_to_save_other_party_from_loss_caused_by_promisor_conduct": "A party promises to save the other from loss caused to that other party by the promisor's conduct",
        "promise_to_save_other_party_from_loss_caused_by_other_person_conduct": "A party promises to save the other from loss caused to that other party by another person's conduct",
    }, all_("contract_exists", any_("promise_to_save_other_party_from_loss_caused_by_promisor_conduct", "promise_to_save_other_party_from_loss_caused_by_other_person_conduct")),
        "The promise and its scope are assertions; loss is not assumed to have occurred. Section 9(6) separately requires an indemnity contract to be in writing; legal effect requires review.", section="67"),
    "s67:guarantor": _term("guarantor", {
        "person_gives_guarantee": "The person gives a guarantee",
    }, "person_gives_guarantee", "This does not establish a valid guarantee or liability; see sections 9(6) and 70 and applicable law.", section="67"),
    "s67:indemnity": _term("indemnity", {
        "undertaking_exists": "An undertaking exists",
        "person_agrees_to_reimburse_another_on_anticipated_loss": "A person agrees to reimburse another upon the occurrence of an anticipated loss",
    }, all_("undertaking_exists", "person_agrees_to_reimburse_another_on_anticipated_loss"),
        "This does not require actual loss as a condition of the definition, or establish a recovery right. Review the separate contract of indemnity definition and section 9(6).", section="67"),
    "s67:principal_debtor": _term("principal debtor", {
        "guarantee_given_in_respect_of_persons_default": "A guarantee is given in respect of the person's default",
    }, "guarantee_given_in_respect_of_persons_default", "This does not infer that default has occurred, establish the guarantee or decide liability.", section="67"),
})


CHECKS.update({
    "s87:bailee": _term("bailee", {
        "goods_delivered_to_person": "Goods are delivered to the person",
    }, "goods_delivered_to_person",
        "This issue check does not establish a bailment or the recipient's rights. Section 88 separately addresses a person already in possession; section 89 addresses delivery. Neither is automatically applied.", section="87"),
    "s87:bailment": _term("bailment", {
        "goods_delivered_by_one_person_to_another": "Goods are delivered by one person to another",
        "delivery_for_some_purpose": "The goods are delivered for a purpose",
        "contract_to_return_goods_when_purpose_accomplished": "There is a contract for the goods to be returned when the purpose is accomplished",
        "contract_to_dispose_of_goods_on_deliverers_direction_when_purpose_accomplished": "There is a contract to dispose of the goods according to the deliverer's direction when the purpose is accomplished",
    }, all_("goods_delivered_by_one_person_to_another", "delivery_for_some_purpose", any_("contract_to_return_goods_when_purpose_accomplished", "contract_to_dispose_of_goods_on_deliverers_direction_when_purpose_accomplished")),
        "The attachment of the deliverer's direction to the return branch requires legal review. This check does not require that the purpose is already accomplished or infer an obligation to return. Sections 88 and 89 address other possession and delivery circumstances and are not automatically applied.", section="87"),
    "s87:bailor": _term("bailor", {
        "person_delivers_goods": "The person delivers the goods",
    }, "person_delivers_goods",
        "This issue check does not establish a bailment or ownership. Section 88 separately addresses bailment by a person already in possession and the status of the owner; it is not automatically applied.", section="87"),
    "s87:pledge": _term("pledge", {
        "bailment_of_goods": "There is a bailment of goods",
        "bailment_as_security_for_payment_of_debt": "The goods are bailed as security for payment of a debt",
        "bailment_as_security_for_performance_of_promise": "The goods are bailed as security for performance of a promise",
    }, all_("bailment_of_goods", any_("bailment_as_security_for_payment_of_debt", "bailment_as_security_for_performance_of_promise")),
        "Bailment and security are asserted, not automatically inferred from other checks. This does not determine the validity, priority, enforcement or redemption of the pledge; review sections 109–115 and other applicable law.", section="87"),
    "s87:pledgee": _term("pledgee", {
        "pledge_deposited_with_person": "A pledge is deposited with the person",
    }, "pledge_deposited_with_person", "This does not establish a valid pledge, its terms, or any right to retain or sell; review the related provisions.", section="87"),
    "s87:pledgor": _term("pledgor", {
        "person_gives_pledge_to_another": "The person gives a pledge to another person",
    }, "person_gives_pledge_to_another", "The check does not determine title, authority, validity or the rights and obligations of the parties.", section="87"),
    "s117:agent": _term("agent", {
        "person_employed_by_principal_to_do_act_for_principal": "The person is employed by a principal to do an act for that principal",
        "person_employed_by_principal_to_represent_in_dealing_with_third_person": "The person is employed by a principal to represent the principal in dealing with a third person",
    }, any_("person_employed_by_principal_to_do_act_for_principal", "person_employed_by_principal_to_represent_in_dealing_with_third_person"),
        "Employment for a purpose is asserted; the checklist does not require the act or dealing to have occurred. It does not establish authority, capacity, personal employment status, validity or liability; see sections 118–126 and applicable law.", section="117"),
    "s117:principal": _term("principal", {
        "person_employs_agent_to_do_act_for_person": "The person employs an agent to do an act for that person",
        "person_employs_agent_to_represent_in_dealing_with_third_person": "The person employs an agent to represent that person in dealing with a third person",
    }, any_("person_employs_agent_to_do_act_for_person", "person_employs_agent_to_represent_in_dealing_with_third_person"),
        "Employment for a purpose is asserted; no completed act or third-party dealing is required by this check. It does not establish authority, capacity or liability; see the related provisions.", section="117"),
    "s117:sub_agent": _term("sub-agent", {
        "person_employed_by_agent": "The person is employed by an agent",
        "person_acts_under_same_agent_control_in_business_of_agency": "The person acts under that agent's control in the business of the agency",
    }, all_("person_employed_by_agent", "person_acts_under_same_agent_control_in_business_of_agency"),
        "This does not require lawful or proper appointment, or decide responsibility. Sections 124–128 address delegation, sub-agents and other appointed agents; their interaction needs legal review.", section="117"),
})


def available_definition_checks(version_date="2023-12-31"):
    if version_date != "2023-12-31":
        raise ValueError("definition checks are available only for the 2023 edition")
    result = {}
    for key, original in CHECKS.items():
        item = deepcopy(original)
        clause = f", para. ({item['clause']})" if item.get("clause") else ""
        scope = {"1": "Act-wide unless the context otherwise requires",
                 "67": "Part VIII, unless the context otherwise requires",
                 "87": "Part IX, unless the context otherwise requires",
                 "117": "Part X, unless the context otherwise requires"}[item["section"]]
        item.update({"scope": scope,
                     "citation": f"Contracts Act, Cap. 284, s. {item['section']}, definition of {item['term']}{clause} (2023 revised edition)",
                     "review_status": "unreviewed_partial_checklist"})
        result[key] = item
    return result


def analyze_definition(facts, identifier, version_date="2023-12-31"):
    """Evaluate a partial definition clause, never a finding or legal outcome."""
    checks = available_definition_checks(version_date)
    if identifier not in checks:
        raise ValueError("no executable definition checklist for that identifier")
    if not isinstance(facts, dict):
        raise ValueError("facts must be a JSON object")
    model = checks[identifier]
    unknown = set(facts) - set(model["elements"])
    if unknown:
        raise ValueError("unknown fact keys: " + ", ".join(sorted(unknown)))
    entries = []
    for key, label in model["elements"].items():
        value = facts.get(key)
        if value is not None and not isinstance(value, bool):
            raise ValueError(f"{key} must be true, false, or null")
        entries.append({"key": key, "element": label, "value": value,
                        "status": "asserted" if value is True else "disputed_or_absent" if value is False else "unknown"})
    result = evaluate_condition(model["condition"], facts)
    return {"act": deepcopy(ACT_2023), "definition_check": model, "checks": entries,
            "condition_indicator": "asserted_match" if result is True else "not_matched" if result is False else "unknown",
            "notice": "Unreviewed partial definition checklist; assertions are not verified. A not_matched indicator relates only to this modeled condition and does not rule out the definition. No legal consequence is determined. Verify applicable law with a qualified Ugandan lawyer."}
