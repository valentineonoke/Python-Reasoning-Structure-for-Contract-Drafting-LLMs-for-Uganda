"""Additional, partial checklists for section 9 of the 2023 consolidation."""
from .communication import all_, any_, rule

RULES = {
    "10(1)": rule("10(1)", "General capacity to contract", {
        "person_at_least_18": "The person is at least eighteen years old",
        "person_of_sound_mind": "The person is of sound mind at the relevant time",
        "not_disqualified_by_applicable_law": "The person is not disqualified from contracting by applicable law",
    }, all_("person_at_least_18", "person_of_sound_mind", "not_disqualified_by_applicable_law"),
        "The provision describes the general capacity requirements.",
        "Section 10(2) refers to Article 34(4) and (5) of the Constitution; section 11 addresses sound mind. This checklist does not evaluate those provisions or decide capacity."),
    "10(2)": rule("10(2)", "Constitutional provision concerning persons aged sixteen or above", {
        "person_at_least_16": "The person is at least sixteen years old",
        "capacity_as_provided_under_article_34": "Capacity is provided in the circumstances under Article 34(4) and (5) of the Constitution",
    }, all_("person_at_least_16", "capacity_as_provided_under_article_34"),
        "The subsection refers to capacity as provided under the specified constitutional provisions.",
        "This is not a blanket rule that all persons aged sixteen or seventeen have capacity; the Constitution and its scope require independent review."),
    "9(3)": rule("9(3)", "Writing in the form of a data message", {
        "in_form_of_data_message": "The contract is in the form of a data message",
        "accessible_for_subsequent_reference": "It is accessible in a manner usable for subsequent reference",
        "otherwise_in_words": "It is otherwise in words",
    }, all_("in_form_of_data_message", "accessible_for_subsequent_reference", "otherwise_in_words"),
        "The provision describes when a contract in this form is in writing.",
        "Do not infer that other forms of writing are excluded; read section 9 as a whole."),
    "9(5)": rule("9(5)", "Writing requirement based on subject matter value", {
        "subject_matter_exceeds_25_currency_points": "The contract's subject matter exceeds twenty-five currency points",
    }, "subject_matter_exceeds_25_currency_points", "The provision requires a contract above that threshold to be in writing.",
        "No currency conversion, valuation, or legal effect of non-compliance is determined; verify the applicable Schedule and amendments."),
    "9(6)": rule("9(6)", "Writing requirement for guarantee or indemnity", {
        "contract_of_guarantee": "The contract is a contract of guarantee",
        "contract_of_indemnity": "The contract is a contract of indemnity",
    }, any_("contract_of_guarantee", "contract_of_indemnity"),
        "The provision requires a contract of guarantee or indemnity to be in writing.",
        "Section 9(7) refers to the definitions in Part VIII. This checklist does not classify the agreement or determine the effect of non-compliance."),
}
