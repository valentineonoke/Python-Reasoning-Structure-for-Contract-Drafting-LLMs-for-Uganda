"""Unreviewed checklists for Cap. 284 sections 18–21 (2023 revision)."""
from .communication import all_, any_, rule

RULES = {
    "18(1)": rule("18(1)", "Lawful consideration or object", {
        "forbidden_by_law": "The consideration or object is forbidden by law",
        "would_defeat_law": "If permitted, it would defeat a provision of law",
        "fraudulent": "It is fraudulent",
        "involves_injury": "It involves or implies injury to a person or another person's property",
        "court_declared_immoral_or_against_public_policy": "A court has declared it immoral or against public policy",
    }, any_("forbidden_by_law", "would_defeat_law", "fraudulent", "involves_injury", "court_declared_immoral_or_against_public_policy"),
        "The subsection identifies exceptions to lawfulness of consideration or object.", "The legal characterizations and court declaration are asserted, not determined; review subsections 18(2)–(3)."),
    "18(2)": rule("18(2)", "Unlawful consideration or object and recovery", {
        "object_or_consideration_unlawful": "The agreement's object or consideration is unlawful",
        "no_section_18_2_recovery_exception": "None of the recovery exceptions in section 18(2)(a)–(d) applies",
    }, all_("object_or_consideration_unlawful", "no_section_18_2_recovery_exception"),
        "The subsection addresses the agreement's status and restricts specified recovery or compensation suits, subject to stated exceptions.", "The exceptions relate to the recovery restriction; this checklist does not decide agreement validity, the suit or court satisfaction."),
    "18(2)(a)": rule("18(2)(a)", "Recovery exception: ignorance of illegality", {
        "court_satisfied_ignorance_at_relevant_time": "The court is satisfied the plaintiff was ignorant of illegality at the relevant time of payment, delivery or act",
    }, "court_satisfied_ignorance_at_relevant_time", "The subsection states one exception to the section 18(2) recovery restriction.", "The program cannot make a court finding; read the complete exception and section 18(2)."),
    "18(2)(b)": rule("18(2)(b)", "Recovery exception: repudiation before illegality effected", {
        "court_satisfied_illegality_not_effected_on_awareness_and_repudiation": "The court is satisfied the illegal consideration or object had not been effected when the plaintiff became aware and repudiated the agreement",
    }, "court_satisfied_illegality_not_effected_on_awareness_and_repudiation", "The subsection states another exception to the recovery restriction.", "No finding about awareness, repudiation, or timing is inferred."),
    "18(2)(c)": rule("18(2)(c)", "Recovery exception: induced consent", {
        "court_satisfied_plaintiff_consent_induced": "The court is satisfied the plaintiff's consent was induced by fraud, misrepresentation, coercion or undue influence",
    }, "court_satisfied_plaintiff_consent_induced", "The subsection states another exception to the recovery restriction.", "No court finding or causal link is inferred."),
    "18(2)(d)": rule("18(2)(d)", "Recovery exception: protected class", {
        "written_law_declares_illegal_to_protect_class": "A written law declares the agreement illegal to protect a particular class",
        "plaintiff_member_of_protected_class": "The plaintiff is a member of that class",
    }, all_("written_law_declares_illegal_to_protect_class", "plaintiff_member_of_protected_class"), "The subsection states another exception to the recovery restriction.", "Check the written law and its protective purpose."),
    "18(3)": rule("18(3)", "Partly unlawful consideration", {
        "part_of_single_consideration_for_one_or_more_objects_unlawful": "Part of a single consideration for one or more objects is unlawful",
        "one_of_several_considerations_for_single_object_unlawful": "One of several considerations for a single object is unlawful",
    }, any_("part_of_single_consideration_for_one_or_more_objects_unlawful", "one_of_several_considerations_for_single_object_unlawful"), "The subsection addresses the status of the agreement in either circumstance.", "Do not conflate this with every form of partial illegality or severability."),
    "19(1)": rule("19(1)", "Agreement without consideration", {
        "agreement_without_consideration": "The agreement is made without consideration",
        "none_of_section_19_1_exceptions": "None of the exceptions in section 19(1)(a)–(c) applies",
    }, all_("agreement_without_consideration", "none_of_section_19_1_exceptions"), "The subsection addresses the status of agreements without consideration, subject to its exceptions.", "Do not assume an exception is absent from missing information; section 19(2) saves validity of gifts."),
    "19(1)(a)": rule("19(1)(a)", "Exception: written registered agreement based on natural love", {
        "agreement_in_writing": "The agreement is expressed in writing",
        "registered_under_registration_of_documents_act": "It is registered under the Registration of Documents Act",
        "natural_love_and_affection": "It is made on account of natural love and affection",
        "parties_in_near_relation": "The parties stand in a near relation to each other",
    }, all_("agreement_in_writing", "registered_under_registration_of_documents_act", "natural_love_and_affection", "parties_in_near_relation"), "The subsection describes one exception to section 19(1).", "The relationship and registration must be verified."),
    "19(1)(b)": rule("19(1)(b)", "Exception: promise to compensate past acts", {
        "promise_to_compensate_person": "There is a promise to compensate a person wholly or partly",
        "person_already_voluntarily_acted_for_promisor": "The person already voluntarily did something for the promisor",
        "person_already_did_act_promisor_legally_compellable_to_do": "The person already did something the promisor was legally compellable to do",
    }, all_("promise_to_compensate_person", any_("person_already_voluntarily_acted_for_promisor", "person_already_did_act_promisor_legally_compellable_to_do")), "The subsection describes another exception to section 19(1).", "The nature, timing and legal obligation concerning the past act require review."),
    "19(1)(c)": rule("19(1)(c)", "Exception: written promise to pay time-barred debt", {
        "promise_to_pay_debt_wholly_or_partly": "There is a promise to pay the debt wholly or partly",
        "promise_in_writing": "The promise is in writing",
        "signed_by_responsible_person_or_agent": "The responsible person or that person's agent signed it",
        "debt_formerly_enforceable_but_limitation_restricts": "The debt could have been enforced by the creditor but is restricted by the Limitation Act",
    }, all_("promise_to_pay_debt_wholly_or_partly", "promise_in_writing", "signed_by_responsible_person_or_agent", "debt_formerly_enforceable_but_limitation_restricts"), "The subsection describes another exception to section 19(1).", "Do not determine limitation or authority from this checklist alone."),
    "19(2)": rule("19(2)", "Saving for gifts", {
        "gift_given_by_donor_to_donee": "A gift was given by a donor to a donee",
    }, "gift_given_by_donor_to_donee", "The subsection states that section 19 does not affect the validity of a gift given by a donor to a donee.", "It does not establish that a particular gift is valid under other law."),
    "19(3)": rule("19(3)", "Inadequacy and freely given consent", {
        "promisor_consent_freely_given": "The promisor's consent to the agreement was freely given",
        "consideration_inadequate": "The consideration is inadequate",
    }, all_("promisor_consent_freely_given", "consideration_inadequate"), "The subsection says the agreement is not void merely because consideration is inadequate.", "Section 19(4) permits inadequacy to be considered on free consent; this is not a general validity finding."),
    "19(4)": rule("19(4)", "Inadequacy as evidence on free consent", {
        "consideration_inadequate": "The consideration is inadequate",
    }, "consideration_inadequate", "The court may take inadequacy into account in deciding whether consent was freely given.", "This is a matter for the court; no lack of consent is inferred."),
    "20(1)": rule("20(1)", "Restraint of lawful profession, trade or business", {
        "agreement_restrains_lawful_profession_trade_or_business": "The agreement restrains a person from a lawful profession, trade or business",
        "not_reasonable_as_to_parties": "The restraint is not reasonable regarding the parties' interests",
        "not_reasonable_as_to_public": "The restraint is not reasonable regarding the public interest",
    }, all_("agreement_restrains_lawful_profession_trade_or_business", any_("not_reasonable_as_to_parties", "not_reasonable_as_to_public")), "The subsection addresses voidness to the extent of restraint unless it is reasonable in respect of both interests.", "Reasonableness and burden are not inferred; review sections 20(2) and (3)."),
    "20(2)": rule("20(2)", "Necessary protection of proprietary interest", {
        "agreement_restrains_trade": "The agreement restrains trade",
        "restraint_exceeds_necessary_protection_of_promisee_proprietary_interest": "The restraint exceeds what is reasonably necessary to protect a proprietary interest of the promisee",
    }, all_("agreement_restrains_trade", "restraint_exceeds_necessary_protection_of_promisee_proprietary_interest"), "The subsection describes when a trade restraint is not reasonable as to the parties' interests for section 20(1).", "The existence of a proprietary interest and necessity require legal and factual review."),
    "20(3)": rule("20(3)", "Burden concerning reasonableness of restraint", {
        "restraint_under_section_20": "The restraint is assessed under section 20",
    }, "restraint_under_section_20", "The subsection assigns proof of reasonableness as to parties to the promisee, and proof of unreasonableness as to the public to the promisor.", "This is not a finding about whether either burden was met."),
    "21(1)": rule("21(1)", "Restraint of legal proceedings", {
        "absolute_restriction_on_enforcing_contract_rights_by_proceedings": "The agreement absolutely restricts enforcement of contractual rights by legal proceedings",
        "agreement_limits_time_to_enforce_rights": "The agreement limits the time within which the party may enforce rights",
    }, any_("absolute_restriction_on_enforcing_contract_rights_by_proceedings", "agreement_limits_time_to_enforce_rights"), "The subsection addresses voidness to the extent of the specified restriction.", "Section 21(2) contains arbitration savings; the program does not decide if those apply."),
    "21(2)(a)(i)": rule("21(2)(a)(i)", "Saving: future-dispute arbitration agreement", {
        "two_or_more_agree_future_disputes_to_arbitration": "At least two persons agree that future disputes on a subject shall go to arbitration",
        "only_arbitral_amount_recoverable_for_referred_dispute": "They agree only the awarded amount is recoverable for the referred dispute",
    }, all_("two_or_more_agree_future_disputes_to_arbitration", "only_arbitral_amount_recoverable_for_referred_dispute"), "Section 21 does not render the described arbitration agreement illegal.", "This saving alone does not establish validity under other applicable law."),
    "21(2)(a)(ii)": rule("21(2)(a)(ii)", "Saving: written agreement to arbitrate existing question", {
        "written_agreement_by_two_or_more": "At least two persons make an agreement in writing",
        "refers_existing_question_to_arbitration": "It refers a question already arisen to arbitration",
    }, all_("written_agreement_by_two_or_more", "refers_existing_question_to_arbitration"), "Section 21 does not render the described agreement illegal.", "This saving alone does not establish validity under other applicable law."),
    "21(2)(b)": rule("21(2)(b)", "Saving for references to arbitration under law", {
        "reference_to_arbitration_under_law": "There is a reference to arbitration under law",
    }, "reference_to_arbitration_under_law", "The subsection states section 21 does not affect such a reference.", "Determine the applicable arbitration law separately."),
}
