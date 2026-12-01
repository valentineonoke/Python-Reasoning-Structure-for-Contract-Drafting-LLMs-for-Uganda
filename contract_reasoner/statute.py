"""A deliberately limited, versioned model of the Contracts Act 2010.

The descriptions are paraphrases, not a replacement for the legislative text.
"""

ACT = {
    "title": "Uganda Contracts Act, 2010 (Act 7 of 2010)",
    "version_date": "2010-05-28",
    "source": "https://ulii.org/akn/ug/act/2010/7/eng@2010-05-28/source",
    "version_warning": "Historical text, published 2010 and commenced 15 September 2011; check amendments and the law applicable at the relevant date.",
}

DEFINITIONS = {
    "acceptance": {"section": "2", "description": "Assent to an offer by the person to whom the offer is made."},
    "agreement": {"section": "2", "description": "A promise or set of promises forming consideration for each other."},
}

RULES = {
    "10(1)": {
        "section": "10(1)",
        "description": "An agreement amounts to a contract when it is made with free consent by parties with capacity, for lawful consideration and a lawful object, and with an intention to be legally bound.",
        "elements": {
            "agreement": "An agreement exists",
            "free_consent": "The parties consented freely",
            "capacity": "The parties have capacity to contract",
            "lawful_consideration": "The consideration is lawful",
            "lawful_object": "The object is lawful",
            "intention_to_be_legally_bound": "The parties intend to be legally bound",
        },
        "limitations": "This is not a complete validity test. Other provisions, exceptions, factual findings and case law may apply.",
    }
}

# The 2023 revision renumbered provisions. Keep the historical model and
# revised model separately identified; do not silently translate case links.
ACT_2023 = {
    "title": "Uganda Contracts Act (Chapter 284), revised consolidation",
    "version_date": "2023-12-31",
    "source": "https://ulii.org/akn/ug/act/2010/7/eng@2023-12-31",
    "version_warning": "Source as at 31 December 2023; check later changes and law applicable at the relevant date.",
}
RULE_2023 = {**RULES["10(1)"], "section": "9(1)"}
DEFINITIONS_2023 = {term: {**definition, "section": "1"} for term, definition in DEFINITIONS.items()}

# These models are issue-spotting checklists. Their conditions are supplied by
# users; no legal fact, exception, temporal applicability or outcome is inferred.
ADDITIONAL_RULES_2023 = {
    "17": {
        "section": "17",
        "description": "An agreement entered into by mistake about a law in force in Uganda is addressed by the mistake-of-law provision.",
        "elements": {"contract_entered_due_to_mistake_about_ugandan_law": "Contract entered into by mistake concerning a law in force in Uganda"},
        "limitations": "An asserted element flags a possible issue only. Verify the wording, applicable law, judicial interpretation and all relevant facts.",
    },
    "22": {
        "section": "22",
        "description": "The uncertainty provision addresses an agreement whose meaning is neither certain nor capable of being made certain.",
        "elements": {"meaning_not_certain": "The agreement's meaning is not certain", "meaning_not_capable_of_being_made_certain": "The meaning is not capable of being made certain"},
        "limitations": "An asserted element flags a possible issue only. Verify the wording, applicable law, judicial interpretation and all relevant facts.",
    },
}
