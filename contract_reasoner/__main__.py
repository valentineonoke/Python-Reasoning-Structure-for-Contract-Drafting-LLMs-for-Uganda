import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import URLError

from .cases import import_cases, load_cases, retrieve, cases_for_section
from .coverage import section_index
from .llm import generate
from .reasoning import analyze, available_rules
from .definition_checks import available_definition_checks, analyze_definition
from .statute import ACT, ACT_2023, DEFINITIONS, DEFINITIONS_2023, DEFINITIONS_PART_VIII_2023, DEFINITIONS_PART_IX_2023, DEFINITIONS_PART_X_2023


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read JSON {path}: {exc}") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description="Ugandan contract-law research prototype")
    sub = parser.add_subparsers(dest="command", required=True)
    imp = sub.add_parser("import-cases", help="import a reviewed JSON array of case records")
    imp.add_argument("--input", required=True)
    imp.add_argument("--cases", required=True, help="local corpus JSON path")
    coverage = sub.add_parser("coverage", help="list the 2023 section inventory and formalization status")
    coverage.add_argument("--section", help="section number or Schedule")
    definitions = sub.add_parser("definitions", help="list unreviewed paraphrases of interpretation terms")
    definitions.add_argument("--version", choices=("2010-05-28", "2023-12-31"), default="2023-12-31")
    definitions.add_argument("--term", help="show one exact definition term")
    dc = sub.add_parser("definition-checks", help="inspect partial, unreviewed definition checklists")
    dc.add_argument("--version", choices=("2010-05-28", "2023-12-31"), default="2023-12-31")
    dc.add_argument("--check", help="exact definition checklist identifier")
    da = sub.add_parser("analyze-definition", help="assess assertions against a definition checklist")
    da.add_argument("--version", choices=("2010-05-28", "2023-12-31"), default="2023-12-31")
    da.add_argument("--check", required=True, help="exact definition checklist identifier")
    da.add_argument("--facts", required=True, help="JSON file with true/false/null assertions")
    rules = sub.add_parser("rules", help="inspect implemented checklists and their required fact fields")
    rules.add_argument("--version", choices=("2010-05-28", "2023-12-31"), default="2023-12-31")
    rules.add_argument("--rule", help="show one exact provision identifier")
    search = sub.add_parser("search-cases", help="search reviewed cases linked to a specific edition and section")
    search.add_argument("--cases", required=True)
    search.add_argument("--version", required=True, choices=("2010-05-28", "2023-12-31"))
    search.add_argument("--section", required=True)
    search.add_argument("--query", required=True)
    search.add_argument("--limit", type=int, default=5)
    ana = sub.add_parser("analyze", help="check modeled elements and retrieve similar reviewed cases")
    ana.add_argument("--version", choices=("2010-05-28", "2023-12-31"), default="2023-12-31")
    ana.add_argument("--rule", help="exact modeled provision ID; use the rules command to list them")
    ana.add_argument("--facts", required=True, help="JSON object containing true/false/null element assertions")
    ana.add_argument("--query", default="", help="case search query; can contain sensitive facts")
    ana.add_argument("--cases", help="local corpus JSON path")
    ana.add_argument("--limit", type=int, default=5)
    ana.add_argument("--llm-endpoint", help="HTTPS OpenAI-compatible chat completions endpoint")
    ana.add_argument("--llm-model", help="provider model name")
    ana.add_argument("--confirm-rights-for-llm", action="store_true", help="confirm permission for AI input of all report materials, including ULII-derived content")
    ana.add_argument("--allow-send-data", action="store_true", help="consent to send report and case data to external endpoint")
    args = parser.parse_args(argv)
    try:
        if args.command == "import-cases":
            print(json.dumps({"imported": import_cases(args.cases, read_json(args.input))}))
        elif args.command == "coverage":
            entries = section_index()
            if args.section:
                entries = [entry for entry in entries if entry["section"] == args.section]
                if not entries:
                    raise ValueError("section not found in 2023 inventory")
            print(json.dumps({"notice": "Unreviewed, partial section and provision inventories; indexed-only items are not executable. Partial formalization does not imply full section coverage.", "sections": entries}, indent=2))
        elif args.command == "definitions":
            terms = {**DEFINITIONS_2023, **DEFINITIONS_PART_VIII_2023, **DEFINITIONS_PART_IX_2023, **DEFINITIONS_PART_X_2023} if args.version == "2023-12-31" else DEFINITIONS
            if args.term:
                if args.term not in terms:
                    raise ValueError("definition not found for this version")
                terms = {args.term: terms[args.term]}
            notice = ("Paraphrases only; section 67 definitions apply to Part VIII and section 87 definitions to Part IX and section 117 definitions to Part X, unless context otherwise requires. Check section 9(6) for writing; consult and verify the applicable Act."
                      if args.version == "2023-12-31" else
                      "Historical section 2 paraphrases only; verify their contextual application and the law applicable at the relevant time.")
            print(json.dumps({"version": args.version, "act": ACT_2023 if args.version == "2023-12-31" else ACT, "notice": notice, "definitions": terms}, indent=2, ensure_ascii=False))
        elif args.command == "definition-checks":
            checks = available_definition_checks(args.version)
            if args.check:
                if args.check not in checks:
                    raise ValueError("no executable definition checklist for that identifier")
                checks = {args.check: checks[args.check]}
            print(json.dumps({"version": args.version, "notice": "Partial, unreviewed definition checklists; not legal findings.", "definition_checks": checks}, indent=2, ensure_ascii=False))
        elif args.command == "analyze-definition":
            print(json.dumps(analyze_definition(read_json(args.facts), args.check, args.version), indent=2, ensure_ascii=False))
        elif args.command == "rules":
            available = available_rules(args.version)
            if args.rule:
                if args.rule not in available:
                    raise ValueError("no executable checklist for that section in this version")
                available = {args.rule: available[args.rule]}
            print(json.dumps({"version": args.version, "act": ACT_2023 if args.version == "2023-12-31" else ACT, "rules": available}, indent=2, ensure_ascii=False))
        elif args.command == "search-cases":
            if not Path(args.cases).is_file():
                raise ValueError(f"case corpus does not exist: {args.cases}")
            cases = cases_for_section(load_cases(args.cases), args.version, args.section)
            print(json.dumps({"version": args.version, "act": ACT_2023 if args.version == "2023-12-31" else ACT, "section": args.section,
                              "notice": "Similarity is not authority or legal correctness; human review is required.",
                              "results": retrieve(args.query, cases, args.limit)}, indent=2, ensure_ascii=False))
        else:
            if args.llm_endpoint and not args.allow_send_data:
                raise ValueError("external LLM requires --allow-send-data; report and case data will be transmitted")
            if args.llm_endpoint and not args.confirm_rights_for_llm:
                raise ValueError("external LLM requires --confirm-rights-for-llm; confirm rights for AI input of ULII-derived content")
            if bool(args.llm_endpoint) != bool(args.llm_model):
                raise ValueError("--llm-endpoint and --llm-model must be supplied together")
            if args.cases and not Path(args.cases).is_file():
                raise ValueError(f"case corpus does not exist: {args.cases}")
            report = analyze(read_json(args.facts), args.version, args.rule)
            report["case_search"] = {"query": args.query, "results": retrieve(args.query, cases_for_section(load_cases(args.cases), args.version, report["rule"]["section"]) if args.cases else [], args.limit),
                                     "notice": "Similarity is not precedent, authority, legal correctness, or an outcome prediction. Check decisions and subsequent treatment."}
            if args.llm_endpoint:
                if any(result["case"].get("ai_input_permission") is not True for result in report["case_search"]["results"]):
                    raise ValueError("every retrieved case must explicitly permit AI input before it is sent to an LLM")
                report["llm_narrative_unverified"] = generate(report, args.llm_endpoint, args.llm_model, os.getenv("LLM_API_KEY"))
            print(json.dumps(report, indent=2, ensure_ascii=False))
    except (ValueError, OSError, URLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
