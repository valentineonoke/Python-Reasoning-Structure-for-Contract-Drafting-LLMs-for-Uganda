"""Three-valued statutory element checks; never decides a legal outcome."""
from copy import deepcopy

from .statute import ACT, DEFINITIONS, RULES, ACT_2023, RULE_2023, DEFINITIONS_2023, DEFINITIONS_PART_VIII_2023, DEFINITIONS_PART_IX_2023, DEFINITIONS_PART_X_2023, ADDITIONAL_RULES_2023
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


def evaluate_condition(condition, facts):
    """Evaluate a rule expression with three-valued AND/OR, without guessing."""
    if isinstance(condition, str):
        return facts.get(condition)
    if not isinstance(condition, dict) or len(condition) != 1:
        raise ValueError("invalid rule condition")
    operator, children = next(iter(condition.items()))
    if operator not in ("all", "any") or not isinstance(children, list) or not children:
        raise ValueError("invalid rule condition")
    values = [evaluate_condition(child, facts) for child in children]
    if operator == "all":
        return False if False in values else None if None in values else True
    return True if True in values else None if None in values else False


def available_rules(version_date="2023-12-31"):
    if version_date == "2023-12-31":
        groups = ({"9(1)": RULE_2023}, ADDITIONAL_RULES_2023, COMMUNICATION_RULES,
                  FORMATION_RULES, CONSENT_RULES, VALIDITY_RULES, CONTINGENCY_RULES, PERFORMANCE_RULES, RECIPROCAL_RULES, REMEDY_RULES, GUARANTEE_RULES, BAILMENT_RULES, PLEDGE_RULES, AGENCY_RULES, AGENCY_DUTY_RULES, GAP_RULES)
    elif version_date == "2010-05-28":
        groups = (RULES,)
    else:
        raise ValueError("unsupported statute version")
    merged = {}
    for group in groups:
        for section, value in group.items():
            if section in merged:
                raise ValueError("duplicate modeled provision: " + section)
            suffix = "2023 revised edition" if version_date == "2023-12-31" else "2010 version; historical numbering"
            merged[section] = {**deepcopy(value), "citation": f"Contracts Act, Cap. 284, s. {section} ({suffix})"}
    return merged


def analyze(facts, version_date="2023-12-31", section=None):
    if version_date == "2023-12-31":
        act, definitions = ACT_2023, {**DEFINITIONS_2023, **DEFINITIONS_PART_VIII_2023, **DEFINITIONS_PART_IX_2023, **DEFINITIONS_PART_X_2023}
        available = available_rules(version_date)
        section = section or "9(1)"
        if section not in available:
            raise ValueError("no executable checklist for that section in this version")
        rule = available[section]
    elif version_date == "2010-05-28":
        if section not in (None, "10(1)"):
            raise ValueError("no executable checklist for that section in this version")
        act, rule, definitions = ACT, available_rules(version_date)["10(1)"], DEFINITIONS
    else:
        raise ValueError("unsupported statute version")
    if not isinstance(facts, dict):
        raise ValueError("facts must be a JSON object")
    elements = rule["elements"]
    unknown_keys = set(facts) - set(elements)
    if unknown_keys:
        raise ValueError("unknown fact keys: " + ", ".join(sorted(unknown_keys)))
    checks = []
    for key, label in elements.items():
        value = facts.get(key)
        if value is not None and not isinstance(value, bool):
            raise ValueError(f"{key} must be true, false, or null")
        checks.append({"key": key, "element": label, "value": value,
                       "status": "asserted" if value is True else "disputed_or_absent" if value is False else "unknown"})
    for pair in rule.get("conflicts", []):
        if all(facts.get(key) is True for key in pair):
            raise ValueError("conflicting fact assertions: " + ", ".join(pair))
    indicator = None
    if "condition" in rule:
        value = evaluate_condition(rule["condition"], facts)
        indicator = "asserted_match" if value is True else "not_matched" if value is False else "unknown"
        summary = {
            True: "The modeled condition matches the user's assertions; the legal consequence is not determined.",
            False: "The modeled condition does not match the user's assertions; the legal consequence is not determined.",
            None: "Insufficient information to assess the modeled condition; the legal consequence is not determined.",
        }[value]
    elif any(c["value"] is False for c in checks):
        summary = "At least one modeled element is reported absent or disputed; investigate before reaching a conclusion."
    elif any(c["value"] is None for c in checks):
        summary = "Insufficient information to assess all modeled elements."
    else:
        summary = "All modeled elements were asserted, not independently verified; this is not a validity determination."
    report = {"act": deepcopy(act), "rule": rule, "definitions": deepcopy(definitions),
              "checks": checks, "condition_indicator": indicator, "summary": summary,
              "disclaimer": "Research prototype, not legal advice. Consult a qualified Ugandan lawyer and verify all authorities and their current treatment."}
    if "branches" in rule:
        branches = []
        for branch in rule["branches"]:
            branch_value = evaluate_condition(branch["condition"], facts)
            branches.append({"id": branch["id"],
                             "indicator": "asserted_match" if branch_value is True else "not_matched" if branch_value is False else "unknown",
                             "source_effect_if_applicable": branch["source_effect_if_applicable"]})
        report["branch_indicators"] = branches
        report["branch_notice"] = ("Branch effects describe source wording only if applicable; indicators reflect user assertions, "
                                   "not verified facts, legal conclusions or entitlement. Unknown branches are not determined to apply or fail.")
    return report
