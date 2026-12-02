"""Unreviewed, partial Cap. 284 Part X agency checklists (2023), sections 118–143."""
from .communication import all_, any_, rule

RULES = {
    "118": rule("118", "Capacity to employ an agent", {
        "person_at_least_18": "The person is at least eighteen years old",
        "person_of_sound_mind": "The person is of sound mind",
        "not_disqualified_by_applicable_law_from_appointing_agent": "The person is not disqualified from appointing an agent by applicable law",
    }, all_("person_at_least_18", "person_of_sound_mind", "not_disqualified_by_applicable_law_from_appointing_agent"),
        "The provision addresses capacity to employ an agent under the stated conditions.", "Capacity and applicable law are not determined; no agency is automatically established."),
    "119": rule("119", "Capacity to act as an agent", {
        "person_at_least_18": "The person is at least eighteen years old",
        "person_of_sound_mind": "The person is of sound mind",
        "not_disqualified_by_applicable_law_from_acting_as_agent": "The person is not disqualified from acting as an agent by applicable law",
    }, all_("person_at_least_18", "person_of_sound_mind", "not_disqualified_by_applicable_law_from_acting_as_agent"),
        "The provision addresses capacity to act as an agent under the stated conditions.", "Capacity and applicable law are not determined; no agency is automatically established."),
    "120": rule("120", "Consideration and creation of agency", {
        "creation_of_agency_in_question": "The creation of an agency is in question",
    }, "creation_of_agency_in_question", "The provision states that consideration is not necessary to create an agency.",
        "It does not establish an agency or dispense with other requirements applicable to the arrangement."),
    "121(1)": rule("121(1)", "Express or implied authority", {
        "agent_has_authority": "The agent has authority",
    }, "agent_has_authority", "The subsection states that an agent's authority may be express or implied.", "The existence, type and extent of authority remain to be established."),
    "121(2)": rule("121(2)", "Meaning of express and implied authority", {
        "authority_given_by_spoken_or_written_words": "Authority is given by spoken or written words",
        "authority_to_be_inferred_from_circumstances": "Authority is to be inferred from the circumstances of the case",
    }, any_("authority_given_by_spoken_or_written_words", "authority_to_be_inferred_from_circumstances"),
        "The subsection describes express authority given in words and implied authority inferred from circumstances.",
        "An asserted inference is not an independently determined finding; consider subsection 121(3)."),
    "121(3)": rule("121(3)", "Words in ordinary course of dealing", {
        "spoken_or_written_words_in_ordinary_course_of_dealing": "There are spoken or written words in the ordinary course of a dealing",
    }, "spoken_or_written_words_in_ordinary_course_of_dealing", "The subsection addresses taking those words into account depending on the circumstances.",
        "The model does not decide their evidential weight or infer authority."),
    "122(1)": rule("122(1)", "Authority necessary to do an act", {
        "agent_authorised_to_do_act": "The agent is authorised to do an act",
        "additional_thing_necessary_to_do_act": "The additional thing is necessary to do the authorised act",
        "additional_thing_is_lawful": "The additional thing is lawful",
    }, all_("agent_authorised_to_do_act", "additional_thing_necessary_to_do_act", "additional_thing_is_lawful"),
        "The subsection addresses authority to do a lawful thing necessary to do an authorised act.", "Necessity and lawfulness are not inferred."),
    "122(2)": rule("122(2)", "Authority in carrying on business", {
        "agent_authorised_to_carry_on_business": "The agent is authorised to carry on a business",
        "thing_necessary_for_carrying_on_business": "The thing is necessary for carrying on the business",
        "thing_usually_done_in_course_of_business": "The thing is usually done in the course of conducting the business",
    }, all_("agent_authorised_to_carry_on_business", any_("thing_necessary_for_carrying_on_business", "thing_usually_done_in_course_of_business")),
        "The subsection addresses acts necessary to carry on the business or usually done in conducting it.",
        "Authority, necessity and usual practice require review; the model does not determine legality or other limitations."),
    "123": rule("123", "Agency authority in emergency", {
        "actor_is_agent_of_principal": "The actor is an agent of the principal",
        "emergency_exists": "There is an emergency",
        "act_for_purpose_of_protecting_principal_from_loss": "The act is for the purpose of protecting the principal from loss",
        "act_would_be_done_by_ordinarily_prudent_person_in_similar_circumstances": "A person of ordinary prudence would do the act in similar circumstances",
    }, all_("actor_is_agent_of_principal", "emergency_exists", "act_for_purpose_of_protecting_principal_from_loss", "act_would_be_done_by_ordinarily_prudent_person_in_similar_circumstances"),
        "The provision addresses an agent's authority in an emergency in the stated circumstances.", "Agency, emergency, purpose and the prudent-person comparison require review; the definition checklist does not automatically supply agency status."),
    "124(1)": rule("124(1)", "Personal undertaking and employment of another", {
        "agent_expressly_or_impliedly_undertook_act_personally": "The agent expressly or impliedly undertook to perform the act personally",
        "agent_employs_another_to_perform_act": "The agent employs another to perform the act",
        "no_exception_under_124_2_or_124_3": "Neither the ordinary trade custom exception in section 124(2) nor the nature of the agency exception in section 124(3) applies",
    }, all_("agent_expressly_or_impliedly_undertook_act_personally", "agent_employs_another_to_perform_act", "no_exception_under_124_2_or_124_3"),
        "The subsection addresses the restriction on employing another to perform a personally undertaken act.",
        "Subsections (2)–(3) specify exceptions, while section 125(4) separately addresses delegation of authority. The interaction requires review and exceptions are not inferred absent."),
    "124(2)": rule("124(2)", "Sub-agent permitted by trade custom", {
        "agent_expressly_or_impliedly_undertook_act_personally": "The agent expressly or impliedly undertook to perform the act personally",
        "ordinary_trade_custom_allows_subagent": "The ordinary custom of the trade allows a sub-agent to perform the act",
    }, all_("agent_expressly_or_impliedly_undertook_act_personally", "ordinary_trade_custom_allows_subagent"),
        "The subsection addresses employing a sub-agent notwithstanding section 124(1) when ordinary trade custom allows it.",
        "The custom and its scope require review, as does interaction with section 125(4)."),
    "124(3)": rule("124(3)", "Sub-agent permitted by nature of agency", {
        "agent_expressly_or_impliedly_undertook_act_personally": "The agent expressly or impliedly undertook to perform the act personally",
        "nature_of_agency_allows_subagent": "The nature of the agency allows a sub-agent to perform the act",
    }, all_("agent_expressly_or_impliedly_undertook_act_personally", "nature_of_agency_allows_subagent"),
        "The subsection addresses employing a sub-agent notwithstanding section 124(1) when the agency's nature allows it.",
        "The agency's nature and interaction with section 125(4) require review."),
    "125(1)": rule("125(1)", "Representation by properly appointed sub-agent", {
        "subagent_properly_appointed_by_agent": "The agent properly appointed the sub-agent",
    }, "subagent_properly_appointed_by_agent", "The subsection addresses representation, being bound and responsibility for the sub-agent's acts as if the sub-agent had been originally appointed by the principal.",
        "Proper appointment, scope and interaction with sections 124 and 125(4) require review."),
    "125(2)": rule("125(2)", "Agent's responsibility for sub-agent", {
        "agent_has_subagent": "The agent has a sub-agent",
        "subagent_acts_in_question": "The sub-agent's acts are in question",
    }, all_("agent_has_subagent", "subagent_acts_in_question"), "The subsection addresses the agent's responsibility to the principal for the sub-agent's acts.",
        "Appointment, acts, scope and legal responsibility require review."),
    "125(3)": rule("125(3)", "Sub-agent's responsibility and exceptions", {
        "subagent_acts_in_question": "The sub-agent's acts are in question",
        "no_fraud_or_wilful_wrongdoing": "The case does not involve fraud or wilful wrongdoing",
    }, "subagent_acts_in_question",
        "The subsection addresses the sub-agent's responsibility to the agent, and the distinct position as to the principal subject to an exception for fraud or wilful wrongdoing.",
        "The responsibility-to-agent issue is not conditioned on absence of fraud or wilful wrongdoing. Absence of both exceptions is not inferred; this check does not determine the result where an exception applies."),
    "125(4)": rule("125(4)", "Delegation of agent's authority to act", {
        "agent_delegates_authority_to_act": "The agent delegates the agent's authority to act",
    }, "agent_delegates_authority_to_act", "The subsection states that an agent cannot delegate their authority to act.",
        "The relationship with appointment of sub-agents under sections 124 and 125(1) requires interpretation; no legal conclusion is inferred."),
    "126": rule("126", "Sub-agent appointed without authority", {
        "agent_appointed_subagent_without_authority": "The agent appointed a person to act as sub-agent without authority to do so",
    }, "agent_appointed_subagent_without_authority", "The provision addresses the agent's relationship to the appointed person and responsibility, and whether the principal is represented by or responsible for that person's acts or the person responsible to the principal.",
        "The source's joined 'and' wording requires review of which clauses are conditions and consequences; this checklist flags the issue without settling that construction."),
    "127": rule("127", "Agent authorised to name another person", {
        "agent_has_express_or_implied_authority_to_name_person": "The agent has express or implied authority to name another person to act for the principal in the agency business",
        "agent_named_person_to_act_for_principal": "The agent named a person to act for the principal",
        "part_of_agency_business_entrusted_to_named_person": "A part of the agency business was entrusted to the named person",
    }, all_("agent_has_express_or_implied_authority_to_name_person", "agent_named_person_to_act_for_principal", "part_of_agency_business_entrusted_to_named_person"),
        "The provision addresses the named person's status as not a sub-agent of the principal but an agent for the entrusted part of the agency business.", "The source says 'not a sub-agent of the principal'; the relationship to the appointing agent, authority and the entrusted business require review."),
    "128": rule("128", "Selection of another agent with ordinary prudence", {
        "agent_selects_another_agent_for_principal": "The agent selects another agent for the principal",
        "agent_exercised_ordinary_prudence_in_selection": "The agent exercised the discretion an ordinarily prudent person would in a similar case",
    }, "agent_selects_another_agent_for_principal",
        "The provision addresses the selection standard and the selecting agent's responsibility for the selected agent's acts or negligence where the standard is met.",
        "The duty to exercise discretion is distinct from the qualified non-responsibility for acts or negligence where the standard is met. Ordinary prudence and other applicable duties require review."),
    "129(1)": rule("129(1)", "Ratification or disowning of act", {
        "act_done_by_person_on_behalf_of_another": "A person did an act on behalf of another",
        "act_done_without_other_person_knowledge": "The act was done without that other person's knowledge",
        "act_done_without_other_person_authority": "The act was done without that other person's authority",
    }, all_("act_done_by_person_on_behalf_of_another", any_("act_done_without_other_person_knowledge", "act_done_without_other_person_authority")),
        "The subsection addresses the person on whose behalf the act was done ratifying or disowning it.",
        "The source's 'without the knowledge or authority' wording is modeled as alternative assertions; its construction requires legal review. Knowledge, authority and the validity and effects of ratification require review under sections 129–133."),
    "129(2)": rule("129(2)", "Effect of ratification", {
        "person_ratified_act_done_on_their_behalf": "The person on whose behalf the act was done ratified it",
    }, "person_ratified_act_done_on_their_behalf", "The subsection addresses effects as if the act had been performed under that person's authority.",
        "The checklist does not establish valid ratification; sections 131–133 require separate consideration."),
    "130": rule("130", "Express or implied ratification", {
        "ratification_express": "Ratification is express",
        "ratification_implied_by_conduct": "Ratification is implied by the conduct of the person on whose behalf the act was done",
    }, any_("ratification_express", "ratification_implied_by_conduct"), "The provision addresses express or conduct-implied ratification.",
        "Neither ratification nor its validity is inferred; see section 131."),
    "131": rule("131", "Knowledge for valid ratification", {
        "ratification_of_act_in_question": "Ratification of an act is in question",
        "ratifying_person_knowledge_of_case_facts_is_defective": "The ratifying person's knowledge of the facts of the case is defective",
    }, all_("ratification_of_act_in_question", "ratifying_person_knowledge_of_case_facts_is_defective"),
        "The provision states that valid ratification may only be made by a person whose knowledge of the case facts is not defective.",
        "The extent and significance of any defect require review; complete knowledge alone does not establish valid ratification."),
    "132": rule("132", "Ratification of whole transaction", {
        "person_ratified_unauthorised_act_done_on_their_behalf": "The person ratified an unauthorised act done on their behalf",
        "act_forms_part_of_transaction": "The act forms part of a transaction",
    }, all_("person_ratified_unauthorised_act_done_on_their_behalf", "act_forms_part_of_transaction"),
        "The provision addresses ratification of the whole transaction of which the act forms a part.", "Validity, scope and third-party limits under section 133 require review."),
    "133": rule("133", "Ratification and third-person rights", {
        "act_done_on_behalf_of_person_without_authority": "A person acted on behalf of another without the other's authority",
        "act_if_authorised_would_subject_third_person_to_damages": "If authorised the act would have the effect of subjecting a third person to damages",
        "act_if_authorised_would_terminate_third_person_right_to_interest": "If authorised the act would have the effect of terminating a third person's right to interest",
        "ratification_of_act_in_question": "Ratification of the act is in question",
    }, all_("act_done_on_behalf_of_person_without_authority", any_("act_if_authorised_would_subject_third_person_to_damages", "act_if_authorised_would_terminate_third_person_right_to_interest"), "ratification_of_act_in_question"),
        "The provision states that ratification shall not make the act have either specified effect on a third person in the stated circumstances.",
        "The 2023 source says 'right to interest'; its meaning and the third person's position require legal review. The checklist does not determine valid ratification or rights."),
    "134": rule("134", "Events terminating agency", {
        "agency_exists": "An agency exists",
        "principal_revokes_authority": "The principal revokes authority",
        "agent_renounces_agency_business": "The agent renounces the agency business",
        "agency_business_completed": "The agency business is completed",
        "principal_or_agent_dies": "The principal or agent dies",
        "principal_or_agent_suffers_mental_illness": "The principal or agent suffers from mental illness",
        "principal_adjudicated_insolvent_under_law": "The principal is adjudicated insolvent under law",
        "principal_and_agent_agree_to_terminate": "The principal and agent agree to terminate",
        "purpose_of_agency_frustrated": "The purpose of the agency is frustrated",
    }, all_("agency_exists", any_("principal_revokes_authority", "agent_renounces_agency_business", "agency_business_completed", "principal_or_agent_dies", "principal_or_agent_suffers_mental_illness", "principal_adjudicated_insolvent_under_law", "principal_and_agent_agree_to_terminate", "purpose_of_agency_frustrated")),
        "The provision lists events that terminate agency.", "Sections 135–143 address related restrictions, consequences and timing; the model does not decide whether or when termination takes effect."),
    "135": rule("135", "Agent's interest in subject property", {
        "agent_has_interest_in_property_subject_of_agency": "The agent has an interest in property forming the subject matter of the agency",
        "termination_would_prejudice_that_interest": "Termination would prejudice that interest",
        "no_express_contract_within_section_135": "There is no express contract within the meaning of section 135",
    }, all_("agent_has_interest_in_property_subject_of_agency", "termination_would_prejudice_that_interest", "no_express_contract_within_section_135"),
        "The provision addresses the restriction on termination prejudicing the agent's interest in the absence of an express contract.",
        "The interest, prejudice and what express contract is relevant require interpretation and review; they are not assumed."),
    "136": rule("136", "Revocation before authority exercised", {
        "principal_gave_agent_authority": "The principal gave authority to the agent",
        "authority_not_yet_exercised_to_bind_principal": "The authority has not yet been exercised to bind the principal",
        "section_135_does_not_bar_revocation": "Section 135 does not bar the proposed revocation",
    }, all_("principal_gave_agent_authority", "authority_not_yet_exercised_to_bind_principal", "section_135_does_not_bar_revocation"),
        "The provision addresses a principal's power to revoke authority before it is exercised to bind the principal, subject to section 135.",
        "No conclusion about an interest, exercise, timing or consequences of revocation is inferred."),
    "137": rule("137", "Revocation after partial exercise of authority", {
        "authority_partly_exercised": "The agent's authority was partly exercised",
        "revocation_concerns_acts_or_obligations_arising_from_acts_already_done": "The proposed revocation concerns acts or obligations arising from acts already done under the agency",
    }, all_("authority_partly_exercised", "revocation_concerns_acts_or_obligations_arising_from_acts_already_done"),
        "The provision addresses the restriction on revocation with respect to those acts and obligations.", "Scope and timing of authority and acts require review."),
    "138": rule("138", "Compensation for premature revocation or renunciation", {
        "agency_revoked_or_renounced": "The agency was revoked or renounced",
        "revocation_or_renunciation_without_reasonable_cause": "The revocation or renunciation was without reasonable cause",
        "contrary_to_fixed_period_express_or_implied_contract": "It was contrary to an express or implied contract for the agency to continue for a given period",
    }, all_("agency_revoked_or_renounced", "revocation_or_renunciation_without_reasonable_cause", "contrary_to_fixed_period_express_or_implied_contract"),
        "The provision addresses compensation by the principal or agent, as applicable, to the other party.",
        "Reasonable cause, contract terms, identity of the responsible party and amount require review."),
    "139": rule("139", "Notice of revocation or renunciation", {
        "party_revokes_or_renounces_agency": "A party revokes or renounces an agency",
        "other_party_suffered_damage": "The other party to the agency suffered damage",
    }, "party_revokes_or_renounces_agency", "The provision addresses reasonable notice to the other party and making good any damage suffered.",
        "The damage branch focuses on damage suffered by the other party; its scope and whether the source covers other damage require review. It does not establish causation, liability or amount. The source does not expressly make making good damage conditional on a failure to give reasonable notice; its scope requires review. Consider section 141."),
    "140": rule("140", "Express or implied revocation or renunciation", {
        "principal_revocation_express_or_implied_by_conduct": "The principal's revocation is express or implied by conduct",
        "agent_renunciation_express_or_implied_by_conduct": "The agent's renunciation is express or implied by conduct",
    }, any_("principal_revocation_express_or_implied_by_conduct", "agent_renunciation_express_or_implied_by_conduct"),
        "The provision addresses express or conduct-implied revocation by a principal or renunciation by an agent, respectively.",
        "Conduct and timing must be established independently."),
    "141": rule("141", "When termination of authority takes effect", {
        "termination_of_agent_authority": "The agent's authority has been terminated",
        "termination_not_known_to_agent": "The termination is not known to the agent",
        "termination_not_known_to_third_party": "The termination is not known to the relevant third party",
    }, all_("termination_of_agent_authority", any_("termination_not_known_to_agent", "termination_not_known_to_third_party")),
        "The provision addresses when termination takes effect as to the agent and, separately, as to a third party.",
        "Knowledge is party-specific: an assertion about one person does not determine the other person's position."),
    "142": rule("142", "Protecting interests after principal's death or mental illness", {
        "agency_terminated_by_principal_death": "The agency is terminated by the principal's death",
        "principal_suffers_mental_illness": "The principal suffers from mental illness",
    }, any_("agency_terminated_by_principal_death", "principal_suffers_mental_illness"),
        "The provision addresses the agent taking all reasonable steps to protect and preserve the interests entrusted to them.",
        "The steps required and their reasonableness depend on the circumstances; do not infer an event or compliance."),
    "143": rule("143", "Termination of sub-agent authority", {
        "agent_authority_terminated": "The agent's authority is terminated",
        "subagent_appointed_by_agent": "The sub-agent was appointed by that agent",
    }, all_("agent_authority_terminated", "subagent_appointed_by_agent"),
        "The provision addresses termination of the appointed sub-agent's authority, subject to section 146.",
        "The 2023 source cross-refers to section 146, which concerns agent accounts; the reference and effect require verification. Section 141 timing and other law also require review."),
}

# Branches isolate the source's distinct issues; they do not decide remedies.
RULES["125(3)"]["branches"] = [
    {"id": "responsibility_to_agent", "condition": "subagent_acts_in_question",
     "source_effect_if_applicable": "The subsection addresses the sub-agent's responsibility to the agent for the sub-agent's acts."},
    {"id": "principal_no_fraud_or_wilful_wrongdoing",
     "condition": all_("subagent_acts_in_question", "no_fraud_or_wilful_wrongdoing"),
     "source_effect_if_applicable": "The subsection states the sub-agent is not responsible to the principal, with an exception for fraud or wilful wrongdoing; the exception's effect requires review."},
]
RULES["128"]["branches"] = [
    {"id": "selection_standard", "condition": "agent_selects_another_agent_for_principal",
     "source_effect_if_applicable": "The subsection addresses exercising the discretion of an ordinarily prudent person in a similar case when selecting another agent."},
    {"id": "prudent_selection", "condition": all_("agent_selects_another_agent_for_principal", "agent_exercised_ordinary_prudence_in_selection"),
     "source_effect_if_applicable": "Where the stated discretion is exercised, the subsection addresses non-responsibility to the principal for the selected agent's acts or negligence."},
]
RULES["141"]["branches"] = [
    {"id": "agent_not_aware", "condition": all_("termination_of_agent_authority", "termination_not_known_to_agent"),
     "source_effect_if_applicable": "The provision addresses termination not taking effect before it becomes known to the agent."},
    {"id": "third_party_not_aware", "condition": all_("termination_of_agent_authority", "termination_not_known_to_third_party"),
     "source_effect_if_applicable": "The provision separately addresses termination not taking effect with regard to a third party before it becomes known to that person."},
]

RULES["139"]["branches"] = [
    {"id": "reasonable_notice", "condition": "party_revokes_or_renounces_agency",
     "source_effect_if_applicable": "The provision addresses the revoking or renouncing party giving reasonable notice to the other party."},
    {"id": "damage_suffered", "condition": all_("party_revokes_or_renounces_agency", "other_party_suffered_damage"),
     "source_effect_if_applicable": "The provision addresses making good any damage suffered; the requisite connection and scope require review."},
]

RULES["121(2)"]["branches"] = [
    {"id": "express_authority", "condition": "authority_given_by_spoken_or_written_words",
     "source_effect_if_applicable": "The subsection describes express authority as authority given by spoken or written words."},
    {"id": "implied_authority", "condition": "authority_to_be_inferred_from_circumstances",
     "source_effect_if_applicable": "The subsection describes implied authority as authority to be inferred from the circumstances of the case."},
]
RULES["133"]["branches"] = [
    {"id": "third_person_damages",
     "condition": all_("act_done_on_behalf_of_person_without_authority", "ratification_of_act_in_question", "act_if_authorised_would_subject_third_person_to_damages"),
     "source_effect_if_applicable": "The provision states that ratification shall not make the act have the specified effect of subjecting a third person to damages."},
    {"id": "third_person_right_to_interest",
     "condition": all_("act_done_on_behalf_of_person_without_authority", "ratification_of_act_in_question", "act_if_authorised_would_terminate_third_person_right_to_interest"),
     "source_effect_if_applicable": "The provision states that ratification shall not make the act have the specified effect of terminating a third person's right to interest; the source wording requires interpretation."},
]
