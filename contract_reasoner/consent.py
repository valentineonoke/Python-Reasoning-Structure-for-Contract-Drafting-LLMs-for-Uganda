"""Unreviewed issue-spotting models of Cap. 284, sections 11–16 (2023).

These checklists require legally meaningful facts to be supplied by the user.
They do not infer consent, capacity, remedies, or judicial findings.
"""
from .communication import all_, any_, rule

RULES = {
    "11(1)": rule("11(1)", "Sound mind at time of contracting", {
        "can_understand_contract_at_time": "At the time of contracting the person can understand the contract",
        "can_form_rational_judgment_at_time": "At that time the person can form a rational judgment about its effect on their interests",
    }, all_("can_understand_contract_at_time", "can_form_rational_judgment_at_time"),
        "The subsection describes sound mind for entering a contract.", "Do not equate diagnosis alone with an inability to understand or judge; assess the relevant time and circumstances."),
    "11(2)": rule("11(2)", "Contracting during a period of sound mind", {
        "usually_mentally_ill": "The person is usually suffering from mental illness",
        "sound_mind_at_contract_time": "The person is of sound mind during the relevant period",
    }, all_("usually_mentally_ill", "sound_mind_at_contract_time"),
        "The subsection addresses entering a contract during a period of sound mind.", "Check capacity under section 10 and the time-specific test in section 11(1)."),
    "11(3)": rule("11(3)", "Contracting during a period of mental illness", {
        "usually_sound_mind": "The person is usually of sound mind",
        "occasionally_mentally_ill": "The person occasionally suffers from mental illness",
        "mentally_ill_at_contract_time": "The relevant period is one in which the person is suffering from mental illness",
    }, all_("usually_sound_mind", "occasionally_mentally_ill", "mentally_ill_at_contract_time"),
        "The subsection addresses entering a contract during a period of mental illness.", "Check the statute's time-specific language, section 11(1), constitutional rights and other applicable law; a diagnosis alone is not an automated capacity determination."),
    "12": rule("12", "Free consent and its causes", {
        "consent_exists": "Consent exists",
        "not_caused_by_coercion": "Consent was not caused by coercion",
        "not_caused_by_undue_influence": "Consent was not caused by undue influence",
        "not_caused_by_fraud": "Consent was not caused by fraud",
        "not_caused_by_misrepresentation": "Consent was not caused by misrepresentation",
        "not_caused_by_mistake": "Consent was not caused by mistake, subject to sections 16 and 17",
    }, all_("consent_exists", "not_caused_by_coercion", "not_caused_by_undue_influence", "not_caused_by_fraud", "not_caused_by_misrepresentation", "not_caused_by_mistake"),
        "The provision states when consent is taken to be free.", "Sections 13, 14, 16 and 17 and section 1 definitions provide context. Absence of evidence is not automatically evidence of absence."),
    "13(1)": rule("13(1)", "Undue influence", {
        "relationship_allows_domination": "The relationship puts one party in a position to dominate the other's will",
        "position_used_for_unfair_advantage": "That position is used to obtain an unfair advantage over the other party",
    }, all_("relationship_allows_domination", "position_used_for_unfair_advantage"),
        "The subsection describes a contract induced by undue influence.", "Review sections 13(2)–(5) and section 15(5); neither relationship nor inequality alone proves undue influence."),
    "13(2)": rule("13(2)", "Circumstances relevant to domination", {
        "real_or_apparent_authority": "One party holds real or apparent authority over the other",
        "fiduciary_relationship": "One party stands in a fiduciary relationship to the other",
        "other_capacity_affected_by_age_illness_or_distress": "The other's mental capacity is affected temporarily or permanently by age, illness, or mental or bodily distress",
    }, any_("real_or_apparent_authority", "fiduciary_relationship", "other_capacity_affected_by_age_illness_or_distress"),
        "The subsection identifies circumstances in which a party is taken to be in a position to dominate another's will for section 13(1).", "It does not establish use of the position to gain an unfair advantage."),
    "13(3)": rule("13(3)", "Burden concerning undue influence", {
        "position_to_dominate": "One contracting party is in a position to dominate the other's will",
        "contract_between_parties": "Those parties entered into the contract",
        "transaction_appears_unconscionable": "The transaction appears unconscionable on its face or on the evidence",
    }, all_("position_to_dominate", "contract_between_parties", "transaction_appears_unconscionable"),
        "The subsection places the burden of proving absence of undue influence on the party in the position to dominate.", "Section 13(4) preserves section 111 of the Evidence Act. No evidentiary burden or finding is determined by the program."),
    "13(5)": rule("13(5)", "Fiduciary relationship for section 13", {
        "duties_involving_good_faith_trust_confidence_candor": "One party has duties to the other involving good faith, trust, special confidence and candor",
    }, "duties_involving_good_faith_trust_confidence_candor",
        "The subsection describes a fiduciary relationship for this section and gives examples.", "The examples in the Act and their application require review; a label by itself does not decide the duties or undue influence."),
    "14(1)": rule("14(1)", "Acts capable of inducing consent by fraud", {
        "actor_is_party_conniving_party_or_agent": "An act is committed by a party, with the party's connivance, or by its agent",
        "intent_to_deceive_other_party_or_agent": "There is intent to deceive the other party or that party's agent",
        "intent_to_induce_entry": "There is intent to induce the other party to enter the contract",
        "false_suggestion_not_believed": "A false suggestion is made by a person who does not believe it to be true",
        "concealment_with_knowledge_or_belief": "A fact is concealed by a person with knowledge or belief of the fact",
        "promise_without_intention_to_perform": "A promise is made without intention to perform it",
        "act_intended_to_deceive": "An act is intended to deceive the other party or another person",
        "act_or_omission_declared_fraudulent_by_law": "An act or omission is declared fraudulent by law",
    }, all_("actor_is_party_conniving_party_or_agent", any_("intent_to_deceive_other_party_or_agent", "intent_to_induce_entry"), any_("false_suggestion_not_believed", "concealment_with_knowledge_or_belief", "promise_without_intention_to_perform", "act_intended_to_deceive", "act_or_omission_declared_fraudulent_by_law")),
        "The subsection describes acts and intent relevant to consent induced by fraud.", "These user assertions do not establish intent or causation. Check silence under section 14(2) and voidability under section 15."),
    "14(2)": rule("14(2)", "Mere silence and fraud", {
        "mere_silence_about_relevant_facts": "There is mere silence about facts likely to affect willingness to contract",
        "no_duty_to_speak": "The circumstances impose no duty on the silent person to speak",
        "silence_not_equivalent_to_speech": "The silence is not in itself equivalent to speech",
    }, all_("mere_silence_about_relevant_facts", "no_duty_to_speak", "silence_not_equivalent_to_speech"),
        "The subsection says mere silence is not fraud unless a duty to speak or silence equivalent to speech applies.", "The legal existence of a duty and the effect of silence require independent assessment; do not infer them from missing facts."),
    "15(1)": rule("15(1)", "Voidability where consent is obtained improperly", {
        "consent_obtained_by_coercion": "Consent was obtained by coercion",
        "consent_obtained_by_undue_influence": "Consent was obtained by undue influence",
        "consent_obtained_by_fraud": "Consent was obtained by fraud",
        "consent_obtained_by_misrepresentation": "Consent was obtained by misrepresentation",
    }, any_("consent_obtained_by_coercion", "consent_obtained_by_undue_influence", "consent_obtained_by_fraud", "consent_obtained_by_misrepresentation"),
        "The subsection addresses voidability at the option of the party whose consent was obtained in that manner.", "See the qualifications in sections 15(2)–(5); the program does not exercise an option or decide voidability."),
    "15(2)": rule("15(2)", "Ordinary-diligence qualification", {
        "consent_caused_by_misrepresentation": "Consent was caused by misrepresentation",
        "consent_caused_by_fraudulent_silence": "Consent was caused by silence deemed fraudulent under section 14",
        "means_to_discover_truth_with_ordinary_diligence": "The affected party had the means of discovering the truth with ordinary diligence",
    }, all_(any_("consent_caused_by_misrepresentation", "consent_caused_by_fraudulent_silence"), "means_to_discover_truth_with_ordinary_diligence"),
        "The subsection qualifies voidability in the specified circumstances.", "Do not apply this qualification indiscriminately to all fraud or all grounds in section 15(1)."),
    "15(3)": rule("15(3)", "Fraud or misrepresentation without causation", {
        "fraud_or_misrepresentation_occurred": "Fraud or misrepresentation was effected on a party",
        "did_not_cause_consent": "It did not cause that party to consent to the contract",
    }, all_("fraud_or_misrepresentation_occurred", "did_not_cause_consent"),
        "The subsection addresses fraud or misrepresentation that does not cause consent.", "Causation and any other ground of relief require review."),
    "15(4)": rule("15(4)", "Election to insist on performance", {
        "consent_obtained_by_fraud_or_misrepresentation": "A party's consent was obtained by fraud or misrepresentation",
    }, "consent_obtained_by_fraud_or_misrepresentation",
        "The affected party may, if that party thinks fit, insist on performance and being put in the position as if the representations were true.", "This checklist does not infer that the party elected this remedy."),
    "15(5)": rule("15(5)", "Setting aside for undue influence", {
        "contract_voidable_for_undue_influence": "The contract is voidable because consent was caused by undue influence",
    }, "contract_voidable_for_undue_influence",
        "The subsection addresses absolute setting aside or, where the entitled party received a benefit, setting aside on terms appearing just to the court.", "Benefit, election, terms and court discretion are not determined by this checklist."),
    "16(1)": rule("16(1)", "Mutual mistake of essential fact", {
        "both_parties_mistaken": "Both parties to the agreement are under a mistake",
        "mistake_is_of_essential_fact": "The mistake concerns a fact essential to the agreement",
    }, all_("both_parties_mistaken", "mistake_is_of_essential_fact"),
        "The subsection addresses consent obtained by mistake of essential fact and the agreement's status.", "Section 16(3) qualifies erroneous opinions of value; verify applicable judicial interpretation."),
    "16(2)": rule("16(2)", "One party's mistake of essential fact", {
        "party_mistaken": "One party operates under a mistake",
        "mistake_is_of_essential_fact": "The mistake concerns a fact essential to the contract",
    }, all_("party_mistaken", "mistake_is_of_essential_fact"),
        "The subsection addresses the status of a contract where a party operates under a mistake of essential fact.", "The model follows the cited wording without resolving interpretation, evidential questions or section 16(3)."),
    "16(3)": rule("16(3)", "Erroneous opinion of value", {
        "erroneous_opinion_of_subject_value": "There is an erroneous opinion as to the value of the agreement's subject matter",
    }, "erroneous_opinion_of_subject_value", "The subsection says such an opinion is not deemed a mistake of fact.", "Whether a different mistake of fact exists remains a separate question."),
}
