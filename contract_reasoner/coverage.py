"""Section-level inventory of the 2023 consolidation, not formalized rules.

Headings are short, non-exhaustive topic labels. See the source for full text,
subsections, conditions, exceptions, and cross references.
"""

from .communication import RULES as COMMUNICATION_RULES
from .formation import RULES as FORMATION_RULES
from .consent import RULES as CONSENT_RULES
from .validity import RULES as VALIDITY_RULES
from .contingencies import RULES as CONTINGENCY_RULES
from .performance import RULES as PERFORMANCE_RULES
from .reciprocal import RULES as RECIPROCAL_RULES
from .remedies import RULES as REMEDY_RULES
from .guarantee import RULES as GUARANTEE_RULES
from .bailment import RULES as BAILMENT_RULES
from .pledge import RULES as PLEDGE_RULES
from .agency import RULES as AGENCY_RULES
from .agency_duties import RULES as AGENCY_DUTY_RULES
from .gap_checks import RULES as GAP_RULES
from .provision_index import provision_status
from .definition_checks import available_definition_checks
from .statute import DEFINITIONS_2023, DEFINITIONS_PART_VIII_2023, DEFINITIONS_PART_IX_2023, DEFINITIONS_PART_X_2023, SCHEDULE_2023

SOURCE_2023 = "https://ulii.org/akn/ug/act/2010/7/eng@2023-12-31"
# Indexed by section number (1..170). Labels are not statements of law.
TOPICS = """Interpretation
Communication of offer, acceptance or revocation
Completion of communication
Revocation of offer or acceptance
Mode of revocation of offer
Acceptance to be absolute
Acceptance by performing conditions or receiving consideration
Express or implied promise
Agreements that amount to contracts
Capacity to contract
Sound mind for contracting
Free consent of parties
Undue influence
Fraud
Voidability of agreements without consent
Mistake of fact
Mistake of law
Lawful consideration or objects
Lack of or failure of consideration
Agreement in restraint of profession or trade
Agreement in restraint of legal proceedings
Agreement void for uncertainty
Agreement by way of wager
Agreement to do impossible act
Reciprocal promise to do legal and illegal acts
Alternative promise, one part illegal
Contract contingent on event happening
Contract contingent on event not happening
Contract contingent on conduct of person
Event within specified time
Agreement contingent on impossible event
Obligation of parties
Refusal to accept offer of performance
Refusal of party to perform promise
Person to perform promise
Accepting performance from third person
Joint liability
Obligations of joint promisors
Release of joint promisor
Joint rights
Time and place for performance
Reciprocal obligation to perform
Order of performance of reciprocal promises
Party preventing event on which contract takes effect
Default in performance of reciprocal promises
Failure to perform within fixed time
Application of payment where debt indicated
Application of payment where debt not indicated
Application of payment where no party appropriates
Novation, rescission and alteration
Dispensing with or remitting performance
Consequences of rescission of voidable contract
Advantage under void agreement or contract
Communication of rescission of voidable contract
Promisee failing to afford facilities for performance
Necessaries supplied to person incapable of contracting
Benefit of non-gratuitous act
Responsibility of finder of goods
Money or thing delivered by mistake
Compensation for breach of contract
Compensation where penalty stipulated
Compensation for party rightfully rescinding
Specific performance
Third-party enforcement of contractual term
Discharge by frustration
Variation of contracts
Interpretation: indemnity and guarantee
Rights of indemnity holder when sued
Consideration for guarantee
Liability of guarantor
Revocation of continuing guarantee
Arrangement between persons primarily liable
Discharge of guarantor by variance
Discharge of guarantor by release of principal debtor
Creditor compromise with or time to principal debtor
Agreement with third person to give time to debtor
Forbearance of creditor to sue
Release of co-guarantor
Discharge of guarantor by creditor act or omission
Guarantor rights on payment or performance
Guarantor benefit from securities
Guarantee obtained by misrepresentation
Guarantee conditional on co-guarantor
Implied promise to indemnify guarantor
Contribution by co-guarantors
Co-guarantors bound in different sums
Interpretation: bailment
Bailment by person in possession of goods
Delivery to bailee
Disclosure of faults in bailed goods
Duty of care by bailee
Liability of bailee for loss
Termination of bailment due to act of bailee
Unauthorised use of bailed goods
Mixture of goods of bailee and bailor
Repayment of necessary expenses
Return of bailed goods
Failure to return goods
Termination of gratuitous bailment
Increase or profit from bailed goods
Responsibility of bailor to bailee
Bailment by several joint owners
Re-delivery to bailor without title
Third-party claim to bailed goods
Right of finder of goods
Right of finder to sell
Lien of bailee
General lien of specified professionals
Rights of pledgee
Pledgee retention for debt or promise
Extraordinary expenses of pledgee
Pledgor default
Pledgor redemption on default
Pledge by mercantile agent
Pledge with limited interest
Suit by bailor or bailee against wrongdoer
Interpretation: agency
Capacity to employ agent
Capacity to act as agent
Consideration not necessary
Express or implied authority of agent
Extent of authority of agent
Authority of agent in emergency
Power to delegate
Representation by sub-agent
Sub-agent appointed without authority
Relation between principal and person appointed by agent
Duty of agent in naming another agent
Ratification of acts done without authority
Express or implied ratification
Knowledge requisite for ratification
Effect of ratification
Ratification and rights of third person
Termination of agency
Termination where agent has interest
Revocation of authority by principal
Revocation after authority partly exercised
Compensation for revocation or renunciation
Notice of revocation or renunciation
Express or implied revocation and renunciation
Termination of authority of agent
Termination on death or mental illness of principal
Termination of authority of sub-agent
Duty of agent in conducting business
Skill and diligence required from agent
Accounts of agent
Duty of agent to communicate with principal
Principal's right to repudiate
Principal's right to benefit gained by agent
Agent's right to retain sums received
Duty of agent to pay sums received
Remuneration of agent
Remuneration and misconduct
Lien of agent on principal's property
Indemnity of agent
Principal's non-liability for criminal act
Compensation for injury caused by principal
Enforcement and consequences of agent's contract
Principal's liability where agent exceeds authority
Consequences of notice to agent
Agent enforcing or being bound by contracts
Agent not disclosed
Contract with agent acting as principal
Joint liability of agent and principal
Inducing agent or principal to act on belief
Fraudulently holding out as agent
Person falsely contracting as agent
Principal inducing belief that acts were authorised
Misrepresentation or fraud by agent
Power to amend Schedule""".splitlines()
assert len(TOPICS) == 170


def section_index():
    """Return section-level topics, not interpretations or every legal rule."""
    result = []
    for number, topic in enumerate(TOPICS, 1):
        related = [rule_id for rule_id in COMMUNICATION_RULES if rule_id == str(number) or rule_id.startswith(str(number) + "(")]
        for group in (FORMATION_RULES, CONSENT_RULES, VALIDITY_RULES, CONTINGENCY_RULES, PERFORMANCE_RULES, RECIPROCAL_RULES, REMEDY_RULES, GUARANTEE_RULES, BAILMENT_RULES, PLEDGE_RULES, AGENCY_RULES, AGENCY_DUTY_RULES, GAP_RULES):
            related.extend(rule_id for rule_id in group if rule_id == str(number) or rule_id.startswith(str(number) + "("))
        if number == 9:
            related.insert(0, "9(1)")
        elif number in (17, 22):
            related.append(str(number))
        all_definition_checks = {key: model for key, model in available_definition_checks().items()
                                 if model["section"] == str(number)} if number in (1, 67, 87, 117) else {}
        definition_checks = list(all_definition_checks)
        terms = (DEFINITIONS_2023 if number == 1 else DEFINITIONS_PART_VIII_2023 if number == 67
                 else DEFINITIONS_PART_IX_2023 if number == 87 else DEFINITIONS_PART_X_2023 if number == 117 else {})
        term_inventory = [{"term": term,
                           "status": "partial_checklist" if any(model["term"] == term for model in all_definition_checks.values()) else "paraphrased_only",
                           "checklists": [key for key, model in all_definition_checks.items() if model["term"] == term]}
                          for term in sorted(terms)]
        result.append({"section": str(number), "topic": topic, "version_date": "2023-12-31",
                       "source": SOURCE_2023, "citation": f"Contracts Act, Cap. 284, s. {number} (2023 revised edition)",
                       "coverage": "definitions_partially_formalized" if definition_checks else "definitions_paraphrased_only" if number in (1, 67, 87, 117) else "partial_formalization" if related else "indexed_only",
                       "formalized_subsections": related,
                       "provision_inventory": provision_status(number, set(related), definition_checks),
                       "definition_checklists": definition_checks,
                       "definition_terms": sorted(terms), "definition_term_inventory": term_inventory})
    result.append({"section": "Schedule", "topic": "Currency point", "version_date": "2023-12-31",
                   "source": SOURCE_2023, "citation": SCHEDULE_2023["citation"], "coverage": "value_paraphrased_only", "formalized_subsections": [],
                   "schedule_value": dict(SCHEDULE_2023),
                   "provision_inventory": {"status": "unreviewed_partial_inventory", "provisions": [{"provision": "Schedule", "status": "value_paraphrased_only", "checklist": None}]}})
    return result
