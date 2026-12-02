"""Parallel structural audit of bundled checklists; no external legal text or AI.

Results identify software consistency issues and coverage gaps, not legal truth.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

from .act_workforce import MAX_WORKERS
from .case_pipeline import atomic_json
from .coverage import section_index
from .definition_checks import available_definition_checks
from .reasoning import available_rules, evaluate_condition

ROLES = ("inventory", "provenance", "conditions", "branches", "limitations")
NOTICE = ("Automated structural checks on bundled unreviewed checklists only. "
          "No source text, current law, legal interpretation, correctness or completeness is verified; qualified review is required.")


def finding(code, target, detail):
    return {"code": code, "target": target, "detail": detail}


def condition_leaves(node, depth=0):
    if depth > 20:
        raise ValueError("condition is too deep")
    if isinstance(node, str) and node:
        return {node}
    if not isinstance(node, dict) or len(node) != 1:
        raise ValueError("invalid condition")
    op, children = next(iter(node.items()))
    if op not in ("all", "any") or not isinstance(children, list) or not children:
        raise ValueError("invalid condition")
    return set().union(*(condition_leaves(child, depth + 1) for child in children))


def audit_role(role, entry, rules, definitions):
    section = entry["section"]
    findings = []
    ids = entry.get("formalized_subsections", [])
    def_ids = entry.get("definition_checklists", [])
    models = [(key, rules[key]) for key in ids if key in rules]
    models += [(key, definitions[key]) for key in def_ids if key in definitions]
    if role == "inventory":
        if len(ids) != len(set(ids)) or len(def_ids) != len(set(def_ids)):
            findings.append(finding("duplicate_inventory_entry", section, "An inventory identifier is repeated."))
        for key in ids:
            if key not in rules:
                findings.append(finding("missing_rule", key, "An indexed checklist is not registered."))
            elif key != section and not key.startswith(section + "("):
                findings.append(finding("section_mismatch", key, "The checklist identifier does not match its indexed section."))
        for key in def_ids:
            if key not in definitions:
                findings.append(finding("missing_definition_check", key, "An indexed definition check is not registered."))
            elif definitions[key].get("section") != section:
                findings.append(finding("definition_section_mismatch", key, "A definition check is indexed in a different section."))
    elif role == "provenance":
        parts = urlsplit(entry.get("source", ""))
        if parts.scheme != "https" or not parts.hostname or not entry.get("citation") or entry.get("version_date") != "2023-12-31":
            findings.append(finding("incomplete_source_metadata", section, "The bundled source, citation or edition metadata is incomplete."))
        for key, model in models:
            if not model.get("citation"):
                findings.append(finding("missing_checklist_citation", key, "The checklist has no citation metadata."))
    elif role == "conditions":
        for key, model in models:
            elements = model.get("elements")
            if not isinstance(elements, dict) or not elements:
                findings.append(finding("invalid_elements", key, "The checklist has no usable element mapping."))
                continue
            try:
                used = condition_leaves(model.get("condition"))
                for branch in model.get("branches", []):
                    used |= condition_leaves(branch.get("condition"))
                if used != set(elements):
                    findings.append(finding("element_condition_mismatch", key, "Declared elements differ from the main and branch condition references."))
                if evaluate_condition(model["condition"], {}) is not None:
                    findings.append(finding("unexpected_unknown_result", key, "An empty assertion set did not evaluate to unknown."))
            except (KeyError, TypeError, ValueError, RecursionError):
                findings.append(finding("invalid_condition", key, "A condition has an invalid structure."))
    elif role == "branches":
        for key, model in models:
            elements = model.get("elements", {})
            branches = model.get("branches", [])
            if not isinstance(branches, list):
                findings.append(finding("invalid_branches", key, "Branches must be a list."))
                continue
            branch_ids = []
            for branch in branches:
                if not isinstance(branch, dict) or not isinstance(branch.get("id"), str) or not branch.get("id"):
                    findings.append(finding("invalid_branch", key, "A branch lacks a valid identifier."))
                    continue
                branch_ids.append(branch["id"])
                if not isinstance(branch.get("source_effect_if_applicable"), str) or not branch["source_effect_if_applicable"].strip():
                    findings.append(finding("missing_branch_effect", key, "A branch lacks a conditional effect description."))
            if len(branch_ids) != len(set(branch_ids)):
                findings.append(finding("duplicate_branch_id", key, "Branch identifiers are not unique."))
            for conflict in model.get("conflicts", []):
                if not isinstance(conflict, list) or len(conflict) < 2 or not all(isinstance(k, str) and k in elements for k in conflict):
                    findings.append(finding("invalid_conflict_reference", key, "A conflict references undeclared elements."))
    elif role == "limitations":
        for key, model in models:
            limitation = model.get("limitations")
            if not isinstance(limitation, str) or not limitation.strip():
                findings.append(finding("missing_limitations", key, "The checklist has no limitations text."))
    else:
        raise ValueError("unknown audit role")
    return {"section": section, "role": role, "findings": findings}


def run_audit(workers=4, index=None, rules=None, definitions=None):
    if isinstance(workers, bool) or not isinstance(workers, int) or not 1 <= workers <= MAX_WORKERS:
        raise ValueError("workers must be between 1 and 200")
    index = section_index() if index is None else index
    rules = available_rules() if rules is None else rules
    definitions = available_definition_checks() if definitions is None else definitions
    tasks = [(role, entry) for entry in index for role in ROLES]
    results = []
    failed_tasks = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(audit_role, role, entry, rules, definitions): (role, entry.get("section", "unknown")) for role, entry in tasks}
        for future in as_completed(futures):
            role, section = futures[future]
            try:
                results.append(future.result())
            except Exception:
                failed_tasks += 1
                results.append({"section": section, "role": role,
                                "findings": [finding("role_execution_failed", section, "The local audit role could not complete; inspect the local code and data.")]})
    order = {str(entry.get("section")): i for i, entry in enumerate(index)}
    results.sort(key=lambda item: (order.get(str(item["section"]), len(order)), ROLES.index(item["role"])))
    sections = []
    for entry in index:
        inventory = entry.get("provision_inventory", {}).get("provisions", [])
        section = entry["section"]
        sections.append({"section": section, "topic": entry.get("topic", ""), "coverage": entry.get("coverage", "unknown"),
                         "rule_checklists": len(entry.get("formalized_subsections", [])),
                         "definition_checklists": len(entry.get("definition_checklists", [])),
                         "indexed_only_provisions": sum(1 for item in inventory if item.get("status") == "indexed_only"),
                         "paraphrased_only_terms": sum(1 for item in entry.get("definition_term_inventory", []) if item.get("status") == "paraphrased_only"),
                         "needs_human_review": True,
                         "findings": [f for result in results if result["section"] == section for f in result["findings"]]})
    referenced_rules = {key for entry in index for key in entry.get("formalized_subsections", [])}
    referenced_definitions = {key for entry in index for key in entry.get("definition_checklists", [])}
    global_findings = ([finding("unindexed_rule", key, "A registered checklist is not referenced by the section index.")
                        for key in sorted(set(rules) - referenced_rules)] +
                       [finding("unindexed_definition_check", key, "A registered definition check is not referenced by the section index.")
                        for key in sorted(set(definitions) - referenced_definitions)])
    findings_count = sum(len(result["findings"]) for result in results) + len(global_findings)
    return {"schema": "contract-local-audit-v1", "scope": "Contracts Act, Cap. 284 (2023-12-31), bundled index only",
            "workers_limit": workers, "roles": list(ROLES), "tasks_attempted": len(results),
            "tasks_completed": len(results) - failed_tasks, "tasks_failed": failed_tasks, "sections_indexed": len(index),
            "referenced_registered_rules": len(referenced_rules & set(rules)),
            "referenced_registered_definitions": len(referenced_definitions & set(definitions)),
            "registered_rule_count": len(rules), "registered_definition_count": len(definitions),
            "indexed_only_provisions": sum(item["indexed_only_provisions"] for item in sections),
            "paraphrased_only_terms": sum(item["paraphrased_only_terms"] for item in sections),
            "findings_count": findings_count, "global_findings": global_findings, "sections": sections, "notice": NOTICE}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run local parallel structural checks on the bundled Contracts Act index")
    parser.add_argument("--output", required=True, help="local report directory")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if not 1 <= args.workers <= MAX_WORKERS:
        parser.error("workers must be 1–200")
    output = Path(args.output)
    try:
        output.mkdir(parents=True, exist_ok=True)
        with (output / ".local-audit.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("another local audit is running in this directory")
            report = run_audit(args.workers)
            atomic_json(output / "local-audit.json", report)
        summary = {key: value for key, value in report.items() if key != "sections"}
        print(json.dumps(summary, ensure_ascii=False), flush=True)
        return 0 if report["findings_count"] == 0 else 1
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
