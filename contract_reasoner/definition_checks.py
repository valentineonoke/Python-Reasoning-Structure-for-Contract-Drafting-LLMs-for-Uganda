"""Unreviewed checks for specified definition clauses in Cap. 284 (2023).

These identifiers are scoped to a named definition; they are not numbered
subsections of section 1. User assertions and matches are not legal findings.
"""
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


def available_definition_checks(version_date="2023-12-31"):
    if version_date != "2023-12-31":
        raise ValueError("definition checks are available only for the 2023 edition")
    return {key: {**item, "scope": "Act-wide unless the context otherwise requires",
                  "citation": f"Contracts Act, Cap. 284, s. 1, definition of misrepresentation, para. ({item['clause']}) (2023 revised edition)",
                  "review_status": "unreviewed_partial_checklist"}
            for key, item in CHECKS.items()}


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
    return {"act": ACT_2023, "definition_check": model, "checks": entries,
            "condition_indicator": "asserted_match" if result is True else "not_matched" if result is False else "unknown",
            "notice": "Unreviewed partial definition checklist; assertions are not verified and no legal consequence is determined. Verify applicable law with a qualified Ugandan lawyer."}
