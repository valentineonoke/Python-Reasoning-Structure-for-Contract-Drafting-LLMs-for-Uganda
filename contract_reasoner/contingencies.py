"""Partial issue-spotting checklists for Cap. 284, sections 23–31 (2023)."""
from .communication import all_, any_, rule

RULES = {
    "23(1)": rule("23(1)", "Agreement by unlicensed wager", {
        "agreement_by_way_of_unlicensed_wager": "The agreement is made by way of an unlicensed wager",
    }, "agreement_by_way_of_unlicensed_wager", "The subsection addresses the status of such an agreement.", "The definition in section 23(2), licensing and relevant law require independent review."),
    "23(2)": rule("23(2)", "Wager for purposes of section 23", {
        "promise_to_pay_money_or_other_consideration": "There is a promise to pay money or other consideration",
        "payment_on_occurrence_of_uncertain_event": "Payment is on occurrence of an uncertain event",
    }, all_("promise_to_pay_money_or_other_consideration", "payment_on_occurrence_of_uncertain_event"), "The subsection defines wager for section 23.", "It does not determine whether a wager is unlicensed."),
    "24(1)": rule("24(1)", "Agreement to perform an impossible act", {
        "agreement_to_perform_impossible_act": "An agreement is to do an act impossible to perform",
    }, "agreement_to_perform_impossible_act", "The subsection addresses the status of that agreement.", "Read section 24(4) on the meaning of impossibility and distinguish supervening events under section 24(2)."),
    "24(2)": rule("24(2)", "Supervening impossibility or unlawfulness", {
        "contract_to_do_act": "There is a contract to do an act",
        "act_becomes_impossible_or_unlawful_after_contract": "The act becomes impossible or unlawful after the contract is made",
        "act_becomes_impossible_or_unlawful_due_to_event_promisor_could_not_prevent": "The act becomes impossible or unlawful because of an event the promisor could not prevent",
    }, all_("contract_to_do_act", any_("act_becomes_impossible_or_unlawful_after_contract", "act_becomes_impossible_or_unlawful_due_to_event_promisor_could_not_prevent")), "The subsection addresses a contract becoming void in the stated circumstances.", "The 2023 wording joins an after-contract branch and an event-the-promisor-could-not-prevent branch with 'or'; the relationship, timing and legal construction require review. Consult section 24(4), section 65 and applicable law; causation and exceptions are not inferred."),
    "24(3)": rule("24(3)", "Loss caused by promise to perform impossible act", {
        "promise_to_do_act": "A person promised to do an act",
        "promisor_knew_or_reasonable_diligence_could_know_impossible": "The promisor knew or with reasonable diligence could have known performance was impossible",
        "promisee_did_not_know_impossible_or_unlawful": "The promisee did not know it to be impossible or unlawful",
        "promisee_loss_from_nonperformance": "The promisee suffered loss from non-performance",
    }, all_("promise_to_do_act", "promisor_knew_or_reasonable_diligence_could_know_impossible", "promisee_did_not_know_impossible_or_unlawful", "promisee_loss_from_nonperformance"), "The subsection addresses compensation for loss from non-performance.", "Knowledge, causation and quantification require independent review."),
    "24(4)": rule("24(4)", "Meaning of impossibility for section 24", {
        "no_person_can_perform_in_law_or_course_of_nature": "In law or the course of nature, no person can do or perform the act",
    }, "no_person_can_perform_in_law_or_course_of_nature", "The subsection specifies when an act is taken to be impossible of performance for section 24.", "This is not automatically inferred from inconvenience or one party's inability."),
    "25": rule("25", "Reciprocal legal and illegal promises", {
        "reciprocal_promise_to_do_legal_thing": "A person makes a reciprocal promise first to do a legal thing",
        "promise_to_do_illegal_thing_in_specified_circumstances": "The person also promises to do an illegal thing under specified circumstances",
    }, all_("reciprocal_promise_to_do_legal_thing", "promise_to_do_illegal_thing_in_specified_circumstances"), "The provision distinguishes the legal promise from the illegal promise.", "The facts and separability of promises require review; do not infer general severability."),
    "26": rule("26", "Alternative promise with illegal part", {
        "alternative_promise_with_legal_and_illegal_part": "An alternative promise has one legal and one illegal part",
    }, "alternative_promise_with_legal_and_illegal_part", "The provision addresses enforcement of the legal part of that alternative promise.", "The existence of an alternative promise and legality of each part must be assessed separately."),
    "27": rule("27", "Contingency on an event happening", {
        "contract_contingent_on_uncertain_future_event_happening": "The contract is contingent on an uncertain future event happening",
        "event_has_happened": "The event has happened",
        "event_has_become_impossible": "The event has become impossible",
    }, all_("contract_contingent_on_uncertain_future_event_happening", any_("event_has_happened", "event_has_become_impossible")),
        "The provision addresses enforcement only when the event happens and voidness if it becomes impossible; these are distinct outcomes.", "The program does not choose or determine an outcome; apparent contradictions require review."),
    "28": rule("28", "Contingency on an event not happening", {
        "contract_contingent_on_uncertain_future_event_not_happening": "The contract is contingent on an uncertain future event not happening",
        "event_happening_has_become_impossible": "The event's happening has become impossible",
    }, all_("contract_contingent_on_uncertain_future_event_not_happening", "event_happening_has_become_impossible"), "The provision addresses when such a contract may be enforced, and not before.", "Assess the event and its impossibility; do not infer enforceability from this model alone."),
    "29": rule("29", "Contingency on a person's future conduct", {
        "future_event_is_persons_conduct_at_unspecified_time": "The contingent future event is how a person will act at an unspecified time",
        "person_did_act_making_relevant_conduct_impossible": "The person did something making it impossible to act within a definite time or under further contingencies",
    }, all_("future_event_is_persons_conduct_at_unspecified_time", "person_did_act_making_relevant_conduct_impossible"), "The provision addresses when the event is considered unattainable.", "The meaning of the conduct and timing needs review."),
    "30(1)": rule("30(1)", "Event happening within a specified time", {
        "contract_contingent_on_event_happening_in_fixed_time": "The contract depends on a specified or uncertain event happening within a fixed time",
        "time_expired_and_event_not_happened": "The time expired without the event happening",
        "event_impossible_before_time_expires": "Before the time expired, the event's happening became impossible",
    }, all_("contract_contingent_on_event_happening_in_fixed_time", any_("time_expired_and_event_not_happened", "event_impossible_before_time_expires")), "The subsection addresses the contract's status in either circumstance.", "No dates or event status are inferred."),
    "30(2)": rule("30(2)", "Event not happening within a fixed time", {
        "contract_contingent_on_event_not_happening_in_fixed_time": "The contract depends on a specified or uncertain event not happening within a fixed time",
        "time_expired_and_event_not_happened": "The time expired without the event happening",
        "certain_before_expiry_event_will_not_happen": "Before expiry it became certain the event would not happen",
    }, all_("contract_contingent_on_event_not_happening_in_fixed_time", any_("time_expired_and_event_not_happened", "certain_before_expiry_event_will_not_happen")), "The subsection addresses when that contract may be enforced.", "No legal outcome is decided by the program."),
    "31": rule("31", "Agreement contingent on impossible event", {
        "agreement_contingent_on_impossible_event_happening": "The agreement is contingent on an impossible event happening",
    }, "agreement_contingent_on_impossible_event_happening", "The provision addresses voidness whether or not the parties knew the event was impossible when making the agreement.", "Impossibility and the governing version must be verified."),
}
RULES["27"]["conflicts"] = [["event_has_happened", "event_has_become_impossible"]]

RULES["27"]["branches"] = [
    {"id": "event_happened",
     "condition": all_("contract_contingent_on_uncertain_future_event_happening", "event_has_happened"),
     "source_effect_if_applicable": "The section's event-happening condition is addressed; other conditions of enforceability remain to be reviewed."},
    {"id": "event_impossible",
     "condition": all_("contract_contingent_on_uncertain_future_event_happening", "event_has_become_impossible"),
     "source_effect_if_applicable": "The section states that the contract becomes void when the event becomes impossible."},
]
