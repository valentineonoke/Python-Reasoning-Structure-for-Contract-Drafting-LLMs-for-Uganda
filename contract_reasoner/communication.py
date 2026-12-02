"""Partial checklists for Part II of the 2023 consolidation.

Paraphrases for issue spotting only; these are not judicial findings or an
independently verified, exhaustive representation of the law.
"""


def all_(*items):
    return {"all": list(items)}


def any_(*items):
    return {"any": list(items)}


def rule(section, description, facts, condition, consequence, limitations=""):
    return {
        "section": section,
        "description": description,
        "elements": facts,
        "condition": condition,
        "possible_consequence": consequence,
        "limitations": ("Unreviewed issue-spotting model; verify the original provision, relevant facts, "
                        "related law and judicial interpretation. " + limitations).strip(),
    }


RULES = {
    "2(1)": rule("2(1)", "Communication of an offer by act or omission", {
        "offeror_act_or_omission": "The offeror acts or omits to act",
        "intended_to_communicate_offer": "The offeror intends to communicate the offer by that act or omission",
        "effect_of_communicating_offer": "The act or omission has the effect of communicating the offer",
    }, all_("offeror_act_or_omission", any_("intended_to_communicate_offer", "effect_of_communicating_offer")),
        "The provision describes communication of the offer."),
    "2(2)": rule("2(2)", "Communication of acceptance by act or omission", {
        "acceptor_act_or_omission": "The accepting party acts or omits to act",
        "intended_to_communicate_acceptance": "The party intends to communicate acceptance by that act or omission",
        "effect_of_communicating_acceptance": "The act or omission has the effect of communicating acceptance",
    }, all_("acceptor_act_or_omission", any_("intended_to_communicate_acceptance", "effect_of_communicating_acceptance")),
        "The provision describes communication of acceptance."),
    "2(3)": rule("2(3)", "Communication of revocation by act or omission", {
        "revoking_party_act_or_omission": "The revoking party acts or omits to act",
        "revocation_of_offer_or_acceptance": "The act or omission relates to revocation of an offer or acceptance",
        "intended_to_communicate_revocation": "The party intends to communicate revocation by that act or omission",
        "effect_of_communicating_revocation": "The act or omission has the effect of communicating revocation",
    }, all_("revoking_party_act_or_omission", "revocation_of_offer_or_acceptance", any_("intended_to_communicate_revocation", "effect_of_communicating_revocation")),
        "The provision describes communication of the revocation of an offer or acceptance."),
    "3(1)": rule("3(1)", "Completion of communication of an offer", {
        "offer_known_to_offeree": "The offer has come to the knowledge of the person to whom it was made",
    }, "offer_known_to_offeree", "Communication of the offer is complete when it comes to that person's knowledge."),
    "3(2)(a)": rule("3(2)(a)", "Completion of acceptance against the offeror", {
        "acceptance_in_transmission_to_offeror": "Acceptance has been put in a course of transmission to the offeror",
        "acceptance_outside_acceptor_power": "Acceptance is out of the acceptor's power",
    }, all_("acceptance_in_transmission_to_offeror", "acceptance_outside_acceptor_power"),
        "Communication of acceptance is complete against the offeror at that stage."),
    "3(2)(b)": rule("3(2)(b)", "Completion of acceptance against the acceptor", {
        "acceptance_known_to_offeror": "Acceptance has come to the offeror's knowledge",
    }, "acceptance_known_to_offeror", "Communication of acceptance is complete against the acceptor at that stage."),
    "3(3)(a)": rule("3(3)(a)", "Completion of revocation against its maker", {
        "revocation_in_transmission_to_recipient": "Revocation has been put in a course of transmission to the recipient",
        "revocation_outside_maker_power": "Revocation is out of the maker's power",
    }, all_("revocation_in_transmission_to_recipient", "revocation_outside_maker_power"),
        "Communication of revocation is complete against its maker at that stage."),
    "3(3)(b)": rule("3(3)(b)", "Completion of revocation against the offeree", {
        "revocation_known_to_offeree": "The revocation has come to the offeree's knowledge",
    }, "revocation_known_to_offeree", "The provision addresses completion against the offeree."),
    "4(1)": rule("4(1)", "Timing of revocation of an offer", {
        "before_acceptance_communication_complete": "Communication of acceptance is not yet complete",
    }, "before_acceptance_communication_complete", "The provision allows revocation of an offer before acceptance communication is complete.",
        "Check section 3 and the relevant party's position; this checklist does not infer timing."),
    "4(2)": rule("4(2)", "Timing of revocation of acceptance", {
        "before_acceptance_communication_complete": "Communication of acceptance is not yet complete",
    }, "before_acceptance_communication_complete", "The provision allows revocation of acceptance before its communication is complete.",
        "Check section 3 and the relevant party's position; this checklist does not infer timing."),
    "5(a)": rule("5(a)", "Revocation by notice", {
        "offeror_communicated_revocation_notice": "The offeror communicated notice of revocation to the other party",
    }, "offeror_communicated_revocation_notice", "The Act lists this as a mode of revocation of an offer.", "Check timing and completion under sections 3 and 4."),
    "5(b)": rule("5(b)", "Revocation by lapse of time", {
        "prescribed_time_lapsed": "The time prescribed for acceptance has lapsed",
        "no_time_prescribed": "The offer prescribed no time for acceptance",
        "reasonable_time_lapsed": "A reasonable time has lapsed",
        "no_acceptance_communicated": "Acceptance was not communicated during that time",
    }, any_("prescribed_time_lapsed", all_("no_time_prescribed", "reasonable_time_lapsed", "no_acceptance_communicated")),
        "The Act lists lapse of the prescribed time, or of reasonable time without communicated acceptance if none is prescribed, as a mode of revocation.", "The source attaches 'without communication of the acceptance' to the reasonable-time branch; whether it also qualifies prescribed time requires legal review. Check whether acceptance was already complete before treating lapse as relevant."),
    "5(c)": rule("5(c)", "Revocation by failure of condition precedent", {
        "acceptor_failed_condition_precedent": "The acceptor failed to fulfil a condition precedent to acceptance",
    }, "acceptor_failed_condition_precedent", "The Act lists failure to fulfil a condition precedent as a mode of revocation."),
    "5(d)": rule("5(d)", "Revocation on death or mental illness", {
        "offeror_died_or_has_mental_illness": "The offeror has died or has a mental illness",
        "acceptor_learned_before_acceptance": "The acceptor learned of that fact before acceptance",
    }, all_("offeror_died_or_has_mental_illness", "acceptor_learned_before_acceptance"),
        "The Act lists this as a mode of revocation when the fact comes to the acceptor's knowledge before acceptance."),
    "6(1)": rule("6(1)", "Requirements for acceptance to convert an offer into a promise", {
        "acceptance_absolute": "Acceptance is absolute",
        "acceptance_unqualified": "Acceptance is unqualified",
        "no_manner_prescribed": "The offer prescribes no manner of acceptance",
        "manner_usual_and_reasonable": "Acceptance is expressed in a usual and reasonable manner",
        "manner_prescribed": "The offer prescribes a manner of acceptance",
    }, all_("acceptance_absolute", "acceptance_unqualified", any_(all_("no_manner_prescribed", "manner_usual_and_reasonable"), "manner_prescribed")),
        "The subsection describes absolute, unqualified acceptance and a usual and reasonable manner, except where the offer prescribes the manner.",
        "This partial check represents the express exception in section 6(1)(b); it does not determine whether a prescribed manner was followed, whether a demand was made, or whether the manner was deemed accepted. Review sections 6(2)–(3) separately; their operation is not inferred and this is not a promise-formation determination."),
    "6(2)": rule("6(2)", "Demand for acceptance in prescribed manner", {
        "manner_prescribed": "The offer prescribes a manner of acceptance",
        "acceptance_not_in_prescribed_manner": "Acceptance was not made in the prescribed manner",
        "within_reasonable_time_after_communication": "The time after communication remains reasonable for making the demand",
    }, all_("manner_prescribed", "acceptance_not_in_prescribed_manner", "within_reasonable_time_after_communication"),
        "The offeror may demand acceptance in the prescribed manner within a reasonable time after communication."),
    "6(3)": rule("6(3)", "Failure to demand prescribed manner", {
        "manner_prescribed": "The offer prescribes a manner of acceptance",
        "acceptance_not_in_prescribed_manner": "Acceptance was not made in the prescribed manner",
        "offeror_failed_to_demand_prescribed_manner": "The offeror failed to demand the prescribed manner under section 6(2)",
    }, all_("manner_prescribed", "acceptance_not_in_prescribed_manner", "offeror_failed_to_demand_prescribed_manner"),
        "The provision deems the offeror to have accepted the manner offered by the offeree.",
        "The checklist does not decide whether any other requirement for acceptance is satisfied."),
    "7": rule("7", "Acceptance by performance or receipt of consideration", {
        "offer_conditions_performed": "The conditions of the offer were performed",
        "reciprocal_promise_consideration_accepted": "Consideration offered with the offer for a reciprocal promise was accepted",
    }, any_("offer_conditions_performed", "reciprocal_promise_consideration_accepted"),
        "The provision treats either specified act as acceptance of the offer."),
    "8(2)": rule("8(2)", "Express promise", {
        "offer_or_acceptance_verbal_or_written": "An offer or acceptance of a promise is made verbally or in writing",
    }, "offer_or_acceptance_verbal_or_written", "The provision describes an express promise."),
    "8(3)": rule("8(3)", "Implied promise", {
        "offer_or_acceptance_neither_verbal_nor_written": "An offer or acceptance is made neither verbally nor in writing",
    }, "offer_or_acceptance_neither_verbal_nor_written", "The provision describes an implied promise.",
        "The existence of a promise and the surrounding conduct still require assessment."),
}

# Inputs that cannot both be true; incomplete assertions remain permissible.
RULES["5(b)"]["conflicts"] = [["prescribed_time_lapsed", "no_time_prescribed"]]
RULES["6(1)"]["conflicts"] = [["manner_prescribed", "no_manner_prescribed"]]
