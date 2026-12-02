"""Agency issue branches follow the 2023 source, subject to legal review."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from contract_reasoner.reasoning import analyze, available_rules


class AgencySourceAuditTests(unittest.TestCase):
    def report(self, section, facts):
        report = analyze(facts, section=section)
        self.assertIn("Cap. 284", report["rule"]["citation"])
        self.assertIn("not determined", report["summary"])
        self.assertIn("not verified facts", report["branch_notice"])
        return report, {branch["id"]: branch for branch in report["branch_indicators"]}

    def test_subagent_responsibility_to_agent_not_conditioned_on_exception(self):
        key = "subagent_acts_in_question"
        exception_absent = "no_fraud_or_wilful_wrongdoing"
        report, branches = self.report("125(3)", {key: True})
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertEqual(branches["responsibility_to_agent"]["indicator"], "asserted_match")
        self.assertEqual(branches["principal_no_fraud_or_wilful_wrongdoing"]["indicator"], "unknown")
        report, branches = self.report("125(3)", {key: True, exception_absent: False})
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertEqual(branches["responsibility_to_agent"]["indicator"], "asserted_match")
        self.assertEqual(branches["principal_no_fraud_or_wilful_wrongdoing"]["indicator"], "not_matched")
        self.assertIn("does not determine the result where an exception applies", report["rule"]["limitations"])
        _, branches = self.report("125(3)", {key: True, exception_absent: True})
        self.assertEqual(branches["principal_no_fraud_or_wilful_wrongdoing"]["indicator"], "asserted_match")

    def test_selection_duty_is_distinct_from_prudent_selection_effect(self):
        base = {"agent_selects_another_agent_for_principal": True}
        report, branches = self.report("128", base)
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertEqual(branches["selection_standard"]["indicator"], "asserted_match")
        self.assertEqual(branches["prudent_selection"]["indicator"], "unknown")
        _, branches = self.report("128", {**base, "agent_exercised_ordinary_prudence_in_selection": False})
        self.assertEqual(branches["selection_standard"]["indicator"], "asserted_match")
        self.assertEqual(branches["prudent_selection"]["indicator"], "not_matched")
        _, branches = self.report("128", {**base, "agent_exercised_ordinary_prudence_in_selection": True})
        self.assertEqual(branches["prudent_selection"]["indicator"], "asserted_match")

    def test_notice_to_agent_and_third_person_remain_separate(self):
        base = {"termination_of_agent_authority": True, "termination_not_known_to_agent": True}
        _, branches = self.report("141", base)
        self.assertEqual(branches["agent_not_aware"]["indicator"], "asserted_match")
        self.assertEqual(branches["third_party_not_aware"]["indicator"], "unknown")
        _, branches = self.report("141", {**base, "termination_not_known_to_third_party": False})
        self.assertEqual(branches["third_party_not_aware"]["indicator"], "not_matched")

    def test_loss_profit_and_direct_remote_are_not_conflated(self):
        _, branches = self.report("144(2)", {"agent_acted_contrary_to_144_1": True, "loss_suffered": False, "profit_accrued": True})
        self.assertEqual(branches["loss"]["indicator"], "not_matched")
        self.assertEqual(branches["profit"]["indicator"], "asserted_match")
        _, branches = self.report("145(2)", {"agent_neglect_lack_of_skill_or_misconduct": True, "direct_consequence_to_principal": False, "loss_or_damage_indirectly_or_remotely_caused": True})
        self.assertEqual(branches["direct_consequence"]["indicator"], "not_matched")
        self.assertEqual(branches["indirect_or_remote_loss"]["indicator"], "asserted_match")
        self.assertIn("excludes compensation", branches["indirect_or_remote_loss"]["source_effect_if_applicable"])

    def test_induced_belief_branches_identify_distinct_parties(self):
        base = {"person_contracts_with_agent": True, "person_induced_principal_to_believe_only_agent_liable": True}
        _, branches = self.report("165", base)
        self.assertEqual(branches["agent_induced"]["indicator"], "unknown")
        self.assertEqual(branches["principal_induced"]["indicator"], "asserted_match")
        self.assertIn("principal liable", branches["principal_induced"]["source_effect_if_applicable"])
        self.assertIn("agent liable", branches["agent_induced"]["source_effect_if_applicable"])

    def test_all_branch_fields_are_declared_unique_and_stable(self):
        def leaves(expr):
            if isinstance(expr, str):
                return {expr}
            return set().union(*(leaves(child) for child in next(iter(expr.values()))))
        for section, model in available_rules().items():
            if not model.get("branches"):
                continue
            with self.subTest(section=section):
                ids = [item["id"] for item in model["branches"]]
                self.assertEqual(len(ids), len(set(ids)))
                for branch in model["branches"]:
                    self.assertTrue(leaves(branch["condition"]).issubset(model["elements"]))
                first = analyze({}, section=section)
                self.assertTrue(all(item["indicator"] == "unknown" for item in first["branch_indicators"]))
                self.assertEqual(first, analyze({}, section=section))

    def test_cli_reports_subagent_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"subagent_acts_in_question": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "125(3)", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            branches = {item["id"]: item["indicator"] for item in json.loads(proc.stdout)["branch_indicators"]}
            self.assertEqual(branches["responsibility_to_agent"], "asserted_match")
            self.assertEqual(branches["principal_no_fraud_or_wilful_wrongdoing"], "unknown")


if __name__ == "__main__":
    unittest.main()
