"""Unreviewed, partial Cap. 284 agency duties and effects (2023), sections 144–170."""
from .communication import all_, any_, rule

RULES = {
    "144(1)": rule("144(1)", "Agent conducting principal's business", {
        "agent_conducts_principal_business": "The agent conducts the principal's business",
    }, "agent_conducts_principal_business", "The subsection addresses conducting the business according to the principal's directions, or prevailing local usage and custom for that kind of business if there are no directions.",
        "The existence and terms of directions or applicable usage and custom are not inferred."),
    "144(2)": rule("144(2)", "Loss or profit from conduct contrary to directions or custom", {
        "agent_acted_contrary_to_144_1": "The agent acted contrary to section 144(1)",
        "loss_suffered": "A loss was suffered",
        "profit_accrued": "A profit accrued",
    }, all_("agent_acted_contrary_to_144_1", any_("loss_suffered", "profit_accrued")),
        "The subsection addresses making good loss to the principal or accounting for profit in the specified circumstances.", "The source joins the loss and profit wording with 'and'; the relationship between the conditions and effects requires review. These are separate issues, not a determination that either effect applies independently. The underlying duty, connection, loss and profit require review; no amount is computed."),
    "145(1)": rule("145(1)", "Agent's diligence and skill", {
        "agent_conducts_agency_business": "The agent conducts the agency business",
        "principal_has_notice_of_agent_lack_of_skill": "The principal has notice of the agent's lack of skill",
    }, "agent_conducts_agency_business", "The subsection addresses reasonable diligence and the skill generally possessed in similar business, with a qualification where the principal has notice of the agent's lack of skill.",
        "The notice qualification and its scope, diligence and applicable skill require review; neither notice nor lack of notice, compliance or breach is inferred. The skill issue does not decide whether the notice qualification applies."),
    "145(2)": rule("145(2)", "Direct and remote consequences of agent's conduct", {
        "agent_neglect_lack_of_skill_or_misconduct": "The agent's own neglect, lack of skill or misconduct occurred",
        "direct_consequence_to_principal": "The principal suffered a direct consequence of that conduct",
        "loss_or_damage_indirectly_or_remotely_caused": "The loss or damage was indirectly or remotely caused by that conduct",
    }, all_("agent_neglect_lack_of_skill_or_misconduct", any_("direct_consequence_to_principal", "loss_or_damage_indirectly_or_remotely_caused")),
        "The subsection addresses compensation for direct consequences and excludes loss or damage indirectly or remotely caused by the agent's conduct.",
        "Directness, remoteness, causation and amount are not determined; the branches have different effects."),
    "146": rule("146", "Agent's accounts on demand", {
        "agent_has_principal": "The agent has a principal",
        "principal_demanded_accounts": "The principal demanded accounts",
    }, all_("agent_has_principal", "principal_demanded_accounts"), "The provision addresses the agent rendering proper accounts to the principal on demand.", "Demand and the adequacy of accounts require review."),
    "147": rule("147", "Communication and instructions in difficulty", {
        "agent_encounters_difficulty": "The agent encounters difficulty",
    }, "agent_encounters_difficulty", "The provision addresses using all reasonable diligence to communicate with the principal and seek the principal's instructions.", "Difficulty, diligence and compliance are not determined."),
    "148": rule("148", "Principal's repudiation of agent's own-account dealing", {
        "agent_dealt_on_own_account_in_agency_business": "The agent dealt on their own account in the agency business",
        "agent_did_not_obtain_principal_consent": "The agent did not obtain the principal's consent",
        "agent_did_not_acquaint_principal_with_all_known_material_circumstances": "The agent did not acquaint the principal with all material circumstances known to the agent on the subject",
        "agent_dishonestly_concealed_material_fact": "A material fact was dishonestly concealed from the principal by the agent",
        "agent_dealing_unfavourable_to_principal": "The agent's dealing was unfavourable to the principal",
    }, all_("agent_dealt_on_own_account_in_agency_business", "agent_did_not_obtain_principal_consent", "agent_did_not_acquaint_principal_with_all_known_material_circumstances", any_("agent_dishonestly_concealed_material_fact", "agent_dealing_unfavourable_to_principal")),
        "The provision addresses the principal's option to repudiate the transaction in the stated circumstances.", "The introductory wording joins absence of consent and failure to acquaint the principal with known material circumstances using 'and'; its interpretation requires review. Consent, disclosure, dishonesty or unfavourable dealing, and election require independent review; the indicators do not decide repudiation."),
    "149": rule("149", "Principal's claim to benefit from agent's dealing", {
        "agent_dealt_in_agency_business": "The agent dealt in the agency business",
        "principal_lacked_knowledge": "The principal lacked knowledge of the dealing",
        "principal_did_not_consent": "The principal did not consent to the dealing",
        "benefit_accrued_to_agent_from_transaction": "A benefit accrued to the agent from the transaction",
    }, all_("agent_dealt_in_agency_business", "principal_lacked_knowledge", "principal_did_not_consent", "benefit_accrued_to_agent_from_transaction"),
        "The provision addresses the principal claiming from the agent a benefit accrued from the transaction.", "The source's 'without the knowledge and consent' wording and its application require review; absence of knowledge or consent is not inferred."),
    "150(1)": rule("150(1)", "Agent's retention of sums on principal's account", {
        "agent_received_sums_on_principal_account_in_agency_business": "The agent received sums on the principal's account in the agency business",
        "sum_due_to_agent_for_advances": "A sum is due to the agent for advances made in conducting the business",
        "sum_due_to_agent_for_expenses": "A sum is due to the agent for expenses incurred in conducting the business",
        "remuneration_payable_to_agent": "Remuneration for acting as agent is payable to the agent",
    }, all_("agent_received_sums_on_principal_account_in_agency_business", any_("sum_due_to_agent_for_advances", "sum_due_to_agent_for_expenses", "remuneration_payable_to_agent")),
        "The subsection addresses retention out of sums received for specified advances, expenses and remuneration.", "The source uses 'and' when joining remuneration to the sums for advances or expenses; the branches are issue indicators and do not decide whether those categories operate independently. Amounts due, traceability and section 151 require review; no deduction is computed."),
    "150(2)": rule("150(2)", "Retention of sums from goods sold", {
        "agent_received_sums_on_account_of_goods_sold": "The agent received sums on account of goods sold",
    }, "agent_received_sums_on_account_of_goods_sold", "The subsection addresses retention although all consigned goods may not have been sold or the sale may not be complete.",
        "The 2023 source's scope and relationship with sections 150(1) and 151 require review; this does not determine entitlement to a particular sum."),
    "151": rule("151", "Payment of sums received for principal", {
        "agent_received_sums_on_principal_account": "The agent received sums on the principal's account",
    }, "agent_received_sums_on_principal_account", "The provision addresses payment of those sums to the principal, subject to the deductions under section 150(1).",
        "Any permitted deductions and net amount require separate review; no payment amount is computed."),
    "152": rule("152", "Agent remuneration before completion", {
        "agent_act_not_completed": "Performance of the act is not complete",
        "no_special_contract": "There is no special contract",
    }, all_("agent_act_not_completed", "no_special_contract"), "The provision addresses payment for performance not being made until completion absent a special contract.",
        "Completion and any special contract are not inferred."),
    "153": rule("153", "Remuneration for misconduct", {
        "agent_guilty_of_misconduct_in_part_of_agency_business": "The agent is guilty of misconduct in part of the agency business",
    }, "agent_guilty_of_misconduct_in_part_of_agency_business", "The provision addresses the agent not being entitled to remuneration for that part of the business.",
        "Misconduct, its affected part and any applicable law require review; this does not decide remuneration for other work."),
    "154": rule("154", "Agent's lien on principal's property", {
        "agent_received_principal_goods": "The agent received the principal's goods",
        "amount_due_for_commission_disbursements_or_services_in_respect_of_goods": "An amount is due to the agent for commission, disbursements or services in respect of the goods",
        "amount_not_paid_or_accounted_for_by_principal": "The amount has not been paid or accounted for by the principal",
        "no_contract_to_contrary": "There is no contract to the contrary",
    }, all_("agent_received_principal_goods", "amount_due_for_commission_disbursements_or_services_in_respect_of_goods", "amount_not_paid_or_accounted_for_by_principal", "no_contract_to_contrary"),
        "The provision addresses retaining the principal's goods until the amount is paid or accounted for, absent a contrary contract.",
        "The source refers to goods 'whether movable or immovable' and to amounts for commission, disbursements and services; classification, the joined wording, and interaction with property law require review. The combined amount assertion does not resolve whether all categories must be due."),
    "155(1)": rule("155(1)", "Indemnity for lawful authorised acts", {
        "agent_did_lawful_act": "The agent did a lawful act",
        "act_in_exercise_of_authority_conferred": "The act was in exercise of authority conferred on the agent",
    }, all_("agent_did_lawful_act", "act_in_exercise_of_authority_conferred"), "The subsection addresses the principal indemnifying the agent against consequences of such acts.",
        "Lawfulness, authority and consequences require review; see also sections 155(2) and 156."),
    "155(2)": rule("155(2)", "Indemnity for act done in good faith", {
        "principal_employed_agent_to_do_act": "The principal employed the agent to do the act",
        "agent_did_act_in_good_faith": "The agent did the act in good faith",
    }, all_("principal_employed_agent_to_do_act", "agent_did_act_in_good_faith"),
        "The subsection addresses indemnity for loss, liability and consequences of the act, although third-person rights may be affected.", "Good faith and indemnity are not inferred; section 156 separately concerns criminal acts."),
    "156": rule("156", "Criminal act and non-indemnity", {
        "principal_employed_agent_to_do_criminal_act": "The principal employed the agent to do an act which is criminal",
    }, "principal_employed_agent_to_do_criminal_act", "The provision addresses the principal's non-liability, on an express or implied promise, to indemnify against consequences of that act.",
        "Criminality and application of the provision require review; do not infer that an act is criminal."),
    "157": rule("157", "Agent's injury caused by principal", {
        "principal_neglect_or_lack_of_skill": "The principal was neglectful or lacked skill",
        "agent_injury_caused_by_principal_neglect_or_lack_of_skill": "The agent suffered injury caused by that neglect or lack of skill",
    }, all_("principal_neglect_or_lack_of_skill", "agent_injury_caused_by_principal_neglect_or_lack_of_skill"),
        "The provision addresses the principal compensating the agent for such injury.", "Fault, injury, causation and amount are not determined."),
    "158": rule("158", "Contract and obligations through agent", {
        "contract_entered_into_through_agent": "A contract was entered into through an agent",
        "obligations_arise_from_agent_acts_under_contract": "Obligations arise from acts done by the agent under that contract",
    }, "contract_entered_into_through_agent", "The provision addresses enforcement and legal consequences of a contract entered into through an agent, and separately of obligations arising from the agent's acts under that contract, as if entered into or done by the principal.",
        "The obligation branch requires a separate assertion; a contract alone does not establish that such acts or obligations exist. The source joins the contract and obligations wording with 'and'; the relationship between these issues requires review. Authority, validity, enforceability, existence of obligations and other applicable limits are not inferred."),
    "159(1)": rule("159(1)", "Separable acts exceeding authority", {
        "agent_did_more_than_authorised": "The agent did more than authorised",
        "authorised_part_can_be_separated_from_unauthorised_part": "The authorised part can be separated from the unauthorised part",
    }, all_("agent_did_more_than_authorised", "authorised_part_can_be_separated_from_unauthorised_part"),
        "The subsection addresses only the authorised part being binding between agent and principal.",
        "The 2023 source says 'between the agent and the principal'; do not silently replace it with a third-party formulation. Separability and other rights require review."),
    "159(2)": rule("159(2)", "Inseparable acts exceeding authority", {
        "agent_did_more_than_authorised": "The agent did more than authorised",
        "unauthorised_part_cannot_be_separated_from_authorised_part": "The unauthorised part cannot be separated from the authorised part",
    }, all_("agent_did_more_than_authorised", "unauthorised_part_cannot_be_separated_from_authorised_part"),
        "The subsection addresses the principal not being bound by the transaction in the stated circumstances.", "Separability and other grounds of liability, including section 168, require review."),
    "160": rule("160", "Notice to or information obtained by agent", {
        "notice_given_to_agent_in_course_of_business_for_principal": "Notice was given to the agent in the course of business transacted for the principal",
        "information_obtained_by_agent_in_course_of_business_for_principal": "The agent obtained information in the course of business transacted for the principal",
    }, any_("notice_given_to_agent_in_course_of_business_for_principal", "information_obtained_by_agent_in_course_of_business_for_principal"),
        "The provision addresses legal consequences between the principal and a third party as if notice or information had been given to or obtained by the principal.",
        "The source, course of business and applicable consequences require review; a notice is not inferred from information obtained or vice versa."),
    "161": rule("161", "Agent enforcing or being bound on principal's behalf", {
        "agent_entered_contract_on_behalf_of_principal": "The agent entered the contract on the principal's behalf",
        "no_contract_to_contrary": "There is no contract to the contrary",
        "no_statutory_exception_under_161_a_b_or_c": "None of the exceptions in section 161(a), (b) or (c) applies",
    }, all_("agent_entered_contract_on_behalf_of_principal", "no_contract_to_contrary", "no_statutory_exception_under_161_a_b_or_c"),
        "The provision addresses the agent not enforcing or being bound by the contract in the absence of contrary contract or listed exception.",
        "A contrary contract and the exceptions must be assessed separately; none is inferred absent."),
    "161(a)": rule("161(a)", "Agent dealing for merchant resident abroad", {
        "agent_entered_contract_on_behalf_of_principal": "The agent entered the contract on the principal's behalf",
        "agent_made_contract_for_sale_or_purchase_of_goods_for_merchant_resident_abroad": "The agent made the contract for the sale or purchase of goods for a merchant resident abroad",
    }, all_("agent_entered_contract_on_behalf_of_principal", "agent_made_contract_for_sale_or_purchase_of_goods_for_merchant_resident_abroad"), "The paragraph identifies an exception to section 161's stated general restriction.",
        "It does not decide all consequences of the exception or establish a particular claim."),
    "161(b)": rule("161(b)", "Principal's name not disclosed", {
        "agent_entered_contract_on_behalf_of_principal": "The agent entered the contract on the principal's behalf",
        "agent_did_not_disclose_principal_name": "The agent did not disclose the principal's name",
    }, all_("agent_entered_contract_on_behalf_of_principal", "agent_did_not_disclose_principal_name"), "The paragraph identifies an exception to section 161's stated general restriction.",
        "Whether non-disclosure occurred and the consequences require review, including sections 162–163."),
    "161(c)": rule("161(c)", "Disclosed principal cannot be sued", {
        "agent_entered_contract_on_behalf_of_principal": "The agent entered the contract on the principal's behalf",
        "principal_name_disclosed": "The principal's name was disclosed",
        "principal_cannot_be_sued": "The principal cannot be sued",
    }, all_("agent_entered_contract_on_behalf_of_principal", "principal_name_disclosed", "principal_cannot_be_sued"), "The paragraph identifies an exception to section 161's stated general restriction.",
        "Whether the principal can be sued and the consequences require review."),
    "162(1)": rule("162(1)", "Contract with person unaware of agency", {
        "agent_entered_contract_with_person": "The agent entered into a contract with a person",
        "person_does_not_know_other_is_agent": "The person does not know the other is an agent",
        "person_has_no_reason_to_believe_other_is_agent": "The person has no reason to believe the other is an agent",
    }, all_("agent_entered_contract_with_person", any_("person_does_not_know_other_is_agent", "person_has_no_reason_to_believe_other_is_agent")),
        "The subsection addresses principal-required performance and the other party's rights against the principal as if the agent had been principal.",
        "The source uses 'does not know or does not have reason to believe'; interpretation, timing, section 162(2) and section 163 require review."),
    "162(2)": rule("162(2)", "Refusal following principal's disclosure", {
        "principal_disclosed_self_before_contract_completed": "The principal disclosed themself before the contract was completed",
        "other_party_can_show_would_not_contract_if_principal_identity_known": "The other party can show they would not have contracted if they knew the principal's identity",
        "other_party_can_show_would_not_contract_if_agency_known": "The other party can show they would not have contracted if they knew the agent was not a principal",
    }, all_("principal_disclosed_self_before_contract_completed", any_("other_party_can_show_would_not_contract_if_principal_identity_known", "other_party_can_show_would_not_contract_if_agency_known")),
        "The subsection addresses the other contracting party's option to refuse to fulfil the contract in the specified circumstances.", "Timing, the required showing and any election require review."),
    "163": rule("163", "Performance when agent acts as principal", {
        "person_contracts_with_other_who_is_agent": "A person makes a contract with another who is an agent",
        "person_lacked_knowledge_other_is_agent": "The person lacked knowledge that the other was an agent",
        "person_had_no_reasonable_ground_to_believe_other_is_agent": "The person had no reasonable ground to believe that the other was an agent",
        "principal_requires_contract_performance": "The principal requires performance of the contract",
    }, all_("person_contracts_with_other_who_is_agent", "person_lacked_knowledge_other_is_agent", "person_had_no_reasonable_ground_to_believe_other_is_agent", "principal_requires_contract_performance"),
        "The provision addresses performance being subject to rights and obligations subsisting between the agent and the other contracting party.",
        "Knowledge, reasonable grounds and existing rights require review; compare the wording of section 162(1)."),
    "164": rule("164", "Agent's personal liability and third-party choice", {
        "agent_personally_liable": "The agent is personally liable",
        "person_dealt_with_agent": "The person dealt with the agent",
    }, all_("agent_personally_liable", "person_dealt_with_agent"), "The provision addresses the person holding the agent, principal or both liable.",
        "Personal liability, liability of the principal and any relief are not automatically determined."),
    "165": rule("165", "Inducing a belief about who will be liable", {
        "person_contracts_with_agent": "A person enters into a contract with an agent",
        "person_induced_agent_to_believe_only_principal_liable": "The person induced the agent to act on the belief that only the principal would be liable",
        "person_induced_principal_to_believe_only_agent_liable": "The person induced the principal to act on the belief that only the agent would be liable",
    }, all_("person_contracts_with_agent", any_("person_induced_agent_to_believe_only_principal_liable", "person_induced_principal_to_believe_only_agent_liable")),
        "The provision addresses not subsequently holding the induced agent or principal, as applicable, liable.",
        "The induced party and belief are branch-specific; causation and legal effect require review."),
    "166": rule("166", "Fraudulent representation as agent", {
        "person_fraudulently_represented_authorised_agency": "The person fraudulently represented themself as another's authorised agent",
        "representation_induced_third_person_to_deal_as_agent": "The representation induced a third person to deal with that person as agent",
        "third_person_incurred_loss_or_damage": "The third person incurred loss or damage",
        "alleged_principal_did_not_ratify_acts": "The alleged principal did not ratify the acts",
    }, all_("person_fraudulently_represented_authorised_agency", "representation_induced_third_person_to_deal_as_agent", "third_person_incurred_loss_or_damage", "alleged_principal_did_not_ratify_acts"),
        "The provision addresses compensation of the third person for incurred loss or damage in the stated circumstances.",
        "Fraud, inducement, loss, ratification and amount require review; no ratification is inferred absent."),
    "167": rule("167", "Person falsely holding out as agent", {
        "person_held_out_as_agent": "The person held out as an agent",
        "person_acted_on_own_account_not_as_agent": "The person was acting on their own account, not as an agent",
        "performance_of_contract_in_question": "Performance of a contract is in question",
    }, all_("person_held_out_as_agent", "person_acted_on_own_account_not_as_agent", "performance_of_contract_in_question"),
        "The provision addresses the person not being entitled to require performance of the contract in the stated circumstances.", "The capacity in which the person acted and contract terms require review; no legal outcome is determined."),
    "168": rule("168", "Principal inducing belief of authority", {
        "agent_without_authority_acted_or_incurred_obligation_to_third_person_for_principal": "Without authority the agent acted or incurred an obligation to a third person on the principal's behalf",
        "principal_by_word_or_conduct_induced_third_person_belief_of_authority": "By word or conduct the principal induced the third person to believe the act or obligation was within the agent's authority",
    }, all_("agent_without_authority_acted_or_incurred_obligation_to_third_person_for_principal", "principal_by_word_or_conduct_induced_third_person_belief_of_authority"),
        "The provision addresses the principal being bound by that act or obligation in the stated circumstances.",
        "Authority, principal conduct, inducement and belief require review."),
    "169(1)": rule("169(1)", "Agent's fraud or misrepresentation in principal's business", {
        "agent_made_misrepresentation_or_committed_fraud": "The agent made a misrepresentation or committed fraud",
        "agent_acted_in_course_of_business_for_principal": "The agent was acting in the course of business for the principal",
        "agreement_made_by_agent": "An agreement was made by the agent",
    }, all_("agent_made_misrepresentation_or_committed_fraud", "agent_acted_in_course_of_business_for_principal", "agreement_made_by_agent"),
        "The subsection addresses the effect on the agreement as if the principal made the misrepresentation or committed the fraud.", "Fraud or misrepresentation, scope and effect require review; subsection 169(2) must also be considered."),
    "169(2)": rule("169(2)", "Agent's fraud or misrepresentation in matter outside stated authority", {
        "agent_made_misrepresentation_or_committed_fraud": "The agent made a misrepresentation or committed fraud",
        "matter_does_not_affect_authority_of_principal": "The matter does not affect the authority of the principal",
    }, all_("agent_made_misrepresentation_or_committed_fraud", "matter_does_not_affect_authority_of_principal"),
        "The subsection addresses the misrepresentation or fraud not affecting the principal in the stated circumstances.",
        "The 2023 source says 'authority of a principal'; its meaning and relationship with subsection (1) require interpretation rather than silent correction."),
    "170": rule("170", "Power to amend Schedule", {
        "minister_proposes_schedule_amendment": "The Minister proposes to amend the Schedule",
        "amendment_by_statutory_instrument": "The amendment is by statutory instrument",
        "cabinet_approval_given": "Cabinet approval was given",
    }, all_("minister_proposes_schedule_amendment", "amendment_by_statutory_instrument", "cabinet_approval_given"),
        "The provision addresses the Minister's power to amend the Schedule by statutory instrument with Cabinet approval.",
        "This checklist does not establish that an amendment was validly made, commenced or is in force; verify the law applicable at the relevant time."),
}

# Separate conditional indicators keep distinct consequences distinguishable.
RULES["144(2)"]["branches"] = [
    {"id": "loss", "condition": all_("agent_acted_contrary_to_144_1", "loss_suffered"),
     "source_effect_if_applicable": "The subsection addresses the agent making good loss to the principal."},
    {"id": "profit", "condition": all_("agent_acted_contrary_to_144_1", "profit_accrued"),
     "source_effect_if_applicable": "The subsection addresses the agent accounting for accrued profit."},
]
RULES["145(1)"]["branches"] = [
    {"id": "reasonable_diligence_issue", "condition": "agent_conducts_agency_business",
     "source_effect_if_applicable": "The subsection addresses reasonable diligence; the scope of the notice qualification requires review."},
    {"id": "similar_business_skill_issue", "condition": "agent_conducts_agency_business",
     "source_effect_if_applicable": "The subsection addresses the skill generally possessed in similar business, subject to the source's notice qualification."},
    {"id": "notice_qualification_issue", "condition": all_("agent_conducts_agency_business", "principal_has_notice_of_agent_lack_of_skill"),
     "source_effect_if_applicable": "The subsection refers to the principal having notice of the agent's lack of skill; the scope and effect of that qualification require review."},
]
RULES["145(2)"]["branches"] = [
    {"id": "direct_consequence", "condition": all_("agent_neglect_lack_of_skill_or_misconduct", "direct_consequence_to_principal"),
     "source_effect_if_applicable": "The subsection addresses compensation for direct consequences of the agent's own neglect, lack of skill or misconduct."},
    {"id": "indirect_or_remote_loss", "condition": all_("agent_neglect_lack_of_skill_or_misconduct", "loss_or_damage_indirectly_or_remotely_caused"),
     "source_effect_if_applicable": "The subsection excludes compensation in respect of loss or damage indirectly or remotely caused by that conduct."},
]
RULES["165"]["branches"] = [
    {"id": "agent_induced", "condition": all_("person_contracts_with_agent", "person_induced_agent_to_believe_only_principal_liable"),
     "source_effect_if_applicable": "The provision addresses not subsequently holding the agent liable when the agent was induced to act on the stated belief."},
    {"id": "principal_induced", "condition": all_("person_contracts_with_agent", "person_induced_principal_to_believe_only_agent_liable"),
     "source_effect_if_applicable": "The provision addresses not subsequently holding the principal liable when the principal was induced to act on the stated belief."},
]

RULES["148"]["branches"] = [
    {"id": "dishonest_concealment_issue",
     "condition": all_("agent_dealt_on_own_account_in_agency_business", "agent_did_not_obtain_principal_consent", "agent_did_not_acquaint_principal_with_all_known_material_circumstances", "agent_dishonestly_concealed_material_fact"),
     "source_effect_if_applicable": "The provision addresses a possible principal's option to repudiate where a material fact was dishonestly concealed, subject to the introductory requirements and their interpretation."},
    {"id": "unfavourable_dealing_issue",
     "condition": all_("agent_dealt_on_own_account_in_agency_business", "agent_did_not_obtain_principal_consent", "agent_did_not_acquaint_principal_with_all_known_material_circumstances", "agent_dealing_unfavourable_to_principal"),
     "source_effect_if_applicable": "The provision addresses a possible principal's option to repudiate where the dealing is unfavourable, subject to the introductory requirements and their interpretation."},
]
RULES["150(1)"]["branches"] = [
    {"id": "advances",
     "condition": all_("agent_received_sums_on_principal_account_in_agency_business", "sum_due_to_agent_for_advances"),
     "source_effect_if_applicable": "The subsection addresses retention for sums due to the agent in respect of advances made in conducting the business."},
    {"id": "expenses",
     "condition": all_("agent_received_sums_on_principal_account_in_agency_business", "sum_due_to_agent_for_expenses"),
     "source_effect_if_applicable": "The subsection addresses retention for sums due to the agent in respect of expenses incurred in conducting the business."},
    {"id": "remuneration",
     "condition": all_("agent_received_sums_on_principal_account_in_agency_business", "remuneration_payable_to_agent"),
     "source_effect_if_applicable": "The subsection addresses retention for remuneration payable to the agent for acting as agent."},
]
RULES["158"]["branches"] = [
    {"id": "contract",
     "condition": "contract_entered_into_through_agent",
     "source_effect_if_applicable": "The provision addresses enforcement and legal consequences of the contract as if entered into by the principal."},
    {"id": "obligations_from_acts",
     "condition": all_("contract_entered_into_through_agent", "obligations_arise_from_agent_acts_under_contract"),
     "source_effect_if_applicable": "The provision addresses enforcement and legal consequences of obligations arising from acts done by the agent under the contract as if done by the principal."},
]
RULES["160"]["branches"] = [
    {"id": "notice_given",
     "condition": "notice_given_to_agent_in_course_of_business_for_principal",
     "source_effect_if_applicable": "The provision addresses notice to the agent having, between principal and third party, the same legal consequences as notice given to the principal."},
    {"id": "information_obtained",
     "condition": "information_obtained_by_agent_in_course_of_business_for_principal",
     "source_effect_if_applicable": "The provision addresses information obtained by the agent having, between principal and third party, the same legal consequences as information obtained by the principal."},
]
RULES["162(1)"]["branches"] = [
    {"id": "principal_performance",
     "condition": all_("agent_entered_contract_with_person", any_("person_does_not_know_other_is_agent", "person_has_no_reason_to_believe_other_is_agent")),
     "source_effect_if_applicable": "The subsection addresses the principal being able to require performance of the contract."},
    {"id": "other_party_rights",
     "condition": all_("agent_entered_contract_with_person", any_("person_does_not_know_other_is_agent", "person_has_no_reason_to_believe_other_is_agent")),
     "source_effect_if_applicable": "The subsection addresses the other party having rights against the principal as if the agent had been the principal."},
]
