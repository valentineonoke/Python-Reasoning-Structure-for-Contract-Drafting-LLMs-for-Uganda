"""A deliberately limited, versioned model of the Contracts Act 2010.

The descriptions are paraphrases, not a replacement for the legislative text.
"""

ACT = {
    "title": "Contracts Act, Cap. 284 (historical Act 7 of 2010 numbering)",
    "citation": "Contracts Act, Cap. 284 (2010 version; historical section numbering)",
    "version_date": "2010-05-28",
    "source": "https://ulii.org/akn/ug/act/2010/7/eng@2010-05-28/source",
    "version_warning": "Historical text, published 2010 and commenced 15 September 2011; check amendments and the law applicable at the relevant date.",
}

DEFINITIONS = {
    "acceptance": {"section": "2", "citation": "Contracts Act, Cap. 284, s. 2 (2010 version; historical numbering)", "description": "Assent to an offer by the person to whom the offer is made."},
    "agreement": {"section": "2", "citation": "Contracts Act, Cap. 284, s. 2 (2010 version; historical numbering)", "description": "A promise or set of promises forming consideration for each other."},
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
    "title": "Contracts Act, Cap. 284 (2023 revised consolidation)",
    "citation": "Contracts Act, Cap. 284",
    "version_date": "2023-12-31",
    "source": "https://ulii.org/akn/ug/act/2010/7/eng@2023-12-31",
    "version_warning": "Source as at 31 December 2023; check later changes and law applicable at the relevant date.",
}
RULE_2023 = {**RULES["10(1)"], "section": "9(1)",
             "condition": {"all": list(RULES["10(1)"]["elements"])},
             "possible_consequence": "The subsection describes an agreement amounting to a contract in the stated circumstances.",
             "limitations": "Unreviewed, partial issue checklist; this is not a validity determination. Other provisions, exceptions, factual findings and case law apply. Verify the applicable edition."}
# Concise paraphrases are a navigation aid, not substitutes for the full
# definitions. Section 1 applies unless the context otherwise requires.
DEFINITIONS_2023 = {
    term: {"section": "1", "citation": "Contracts Act, Cap. 284, s. 1 (2023 revised edition)", "description": description, "review_status": "unreviewed_paraphrase"}
    for term, description in {
        "acceptance": "Assent to an offer by the person to whom it was made.",
        "agreement": "A promise or set of promises forming consideration for each other.",
        "coercion": "Committing or threatening an unlawful act, or unlawfully detaining or threatening to detain property, to someone's prejudice and with intent to cause a person to enter an agreement.",
        "consent": "Two or more persons agreeing freely on the same thing in the same sense.",
        "consideration": "A right, interest, profit or benefit to one party, or forbearance, detriment, loss or responsibility given, suffered or undertaken by the other.",
        "consideration for a promise": "At the promisor's desire, the promisee or another person does, abstains from doing, or promises to do or abstain from doing something.",
        "contingent contract": "A contract to do or not do something depending on whether an event collateral to the contract happens or does not happen.",
        "contract": "An agreement enforceable by law as defined in section 9.",
        "currency point": "The value assigned in the Schedule.",
        "documents of title to goods": "Includes specified shipping and warehouse documents and other documents used as proof of possession or control of goods, or authorising or purporting to authorise their holder to transfer or receive the goods; consult the full definition.",
        "mercantile agent": "A person with ordinary-course business authority to sell goods, consign goods for sale, buy goods, or raise money on their security.",
        "Minister": "The Minister responsible for justice.",
        "misrepresentation": "Includes a positive assertion unwarranted by the maker's information, or an untrue assertion believed true; a non-deceptive breach of duty gaining an advantage by prejudicially misleading another; or causing a party to mistake the substance of the agreement's subject, however innocently. Consult the full definition.",
        "offer": "Willingness to do or abstain from doing something, signified to another with a view to obtaining that person's assent.",
        "promise": "An accepted offer.",
        "promisee": "The person who accepts an offer.",
        "promisor": "The person who makes an offer.",
        "reciprocal promises": "Promises forming the consideration or part of the consideration for each other.",
        "void agreement": "An agreement not enforceable by law.",
        "voidable contract": "An agreement enforceable at one party's option but not the other's, which becomes void when it ceases to be enforceable; consult the full definition.",
    }.items()
}

# Static edition-specific paraphrase, not an automatically updated monetary
# conversion. Section 170 permits amendment by statutory instrument with
# Cabinet approval; currentness and application must be checked independently.
SCHEDULE_2023 = {
    "section": "Schedule",
    "citation": "Contracts Act, Cap. 284, Schedule (2023 revised edition)",
    "version_date": "2023-12-31",
    "value_shillings": 20000,
    "description": "One currency point is equivalent to twenty thousand shillings in the 2023 edition.",
    "review_status": "unreviewed_paraphrase",
    "limitations": "Verify the applicable edition, subsequent amendments under section 170 and any calculation before relying on this value.",
}
DEFINITIONS_2023["currency point"]["description"] = SCHEDULE_2023["description"]
DEFINITIONS_2023["currency point"]["schedule_citation"] = SCHEDULE_2023["citation"]
DEFINITIONS_2023["currency point"]["limitations"] = SCHEDULE_2023["limitations"]

# These models are issue-spotting checklists. Their conditions are supplied by
# users; no legal fact, exception, temporal applicability or outcome is inferred.
# Part VIII definitions apply within that Part unless the context otherwise
# requires. Paraphrases are deliberately separate from the general section 1.
DEFINITIONS_PART_VIII_2023 = {
    term: {"section": "67", "citation": "Contracts Act, Cap. 284, s. 67 (2023 revised edition)",
           "description": description, "scope": "Part VIII, unless the context otherwise requires",
           "review_status": "unreviewed_paraphrase"}
    for term, description in {
        "creditor": "A person to whom a guarantee is given.",
        "continuing guarantee": "A guarantee extending to a series of transactions.",
        "contract of guarantee": "A contract to perform a promise or discharge a third person's liability on that person's default, which may be oral or written.",
        "contract of indemnity": "A contract by which a party promises to save another from loss caused by the promisor's or another person's conduct.",
        "guarantor": "A person who gives a guarantee.",
        "indemnity": "An undertaking to reimburse another on the occurrence of an anticipated loss.",
        "principal debtor": "A person in respect of whose default a guarantee is given.",
    }.items()
}
# Do not silently resolve the relationship between these provisions.
for _term in ("contract of guarantee", "contract of indemnity"):
    DEFINITIONS_PART_VIII_2023[_term]["limitations"] = (
        "Section 9(6) separately requires a contract of guarantee or indemnity to be in writing. "
        "The relationship with section 67 and the effect of noncompliance require legal review."
    )

# Definitions here are confined to Part IX, unless the context requires
# otherwise; these paraphrases do not classify a relationship as bailment.
DEFINITIONS_PART_IX_2023 = {
    term: {"section": "87", "citation": "Contracts Act, Cap. 284, s. 87 (2023 revised edition)",
           "description": description, "scope": "Part IX, unless the context otherwise requires",
           "review_status": "unreviewed_paraphrase"}
    for term, description in {
        "bailee": "A person to whom goods are delivered.",
        "bailment": "Delivery of goods by one person to another for a purpose on a contract to return or dispose of them according to the deliverer's directions when the purpose is accomplished.",
        "bailor": "A person who delivers the goods.",
        "pledge": "Bailment of goods as security for payment of a debt or performance of a promise.",
        "pledgee": "A person with whom a pledge is deposited.",
        "pledgor": "A person who gives a pledge to another.",
    }.items()
}

DEFINITIONS_PART_IX_2023["bailment"]["limitations"] = (
    "The attachment of the deliverer's direction to the return branch requires review. "
    "Sections 88 and 89 separately address pre-existing possession and delivery; no automatic inference is made."
)

# Section 117 applies within Part X unless the context otherwise requires.
# These labels do not independently establish that any agency relationship exists.
DEFINITIONS_PART_X_2023 = {
    term: {"section": "117", "citation": "Contracts Act, Cap. 284, s. 117 (2023 revised edition)",
           "description": description, "scope": "Part X, unless the context otherwise requires",
           "review_status": "unreviewed_paraphrase"}
    for term, description in {
        "agent": "A person employed by a principal to act for the principal or represent the principal in dealing with a third person.",
        "principal": "A person who employs an agent to do an act for that person or to represent that person in dealing with a third person.",
        "sub-agent": "A person employed by and acting under the control of an agent in the agency business.",
    }.items()
}

ADDITIONAL_RULES_2023 = {
    "17": {
        "section": "17",
        "description": "An agreement entered into by mistake about a law in force in Uganda is addressed by the mistake-of-law provision.",
        "elements": {"contract_entered_due_to_mistake_about_ugandan_law": "Contract entered into by mistake concerning a law in force in Uganda"},
        "condition": "contract_entered_due_to_mistake_about_ugandan_law",
        "possible_consequence": "The 2023 subsection states that a contract entered into by mistake in respect of a law in force in Uganda is void.",
        "limitations": "The 2023 source's void wording requires verification against authoritative text, amendments, applicable law and judicial interpretation; no mistake, causation, legal effect or voidness is determined by this checklist.",
    },
    "22": {
        "section": "22",
        "description": "The uncertainty provision addresses an agreement whose meaning is neither certain nor capable of being made certain.",
        "elements": {"meaning_not_certain": "The agreement's meaning is not certain", "meaning_not_capable_of_being_made_certain": "The meaning is not capable of being made certain"},
        "condition": {"all": ["meaning_not_certain", "meaning_not_capable_of_being_made_certain"]},
        "possible_consequence": "The section describes an agreement with meaning neither certain nor capable of being made certain as void.",
        "limitations": "This is a partial interpretation of the wording; ascertainment, applicable law and judicial interpretation require review. No voidness is determined.",
    },
}
