"""Additional, partial checklists for section 9 of the 2023 consolidation."""
from .communication import all_, any_, rule

RULES = {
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
