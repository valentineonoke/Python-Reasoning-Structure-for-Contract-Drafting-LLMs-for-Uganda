"""Partial agency checks against the 2023 source; no legal findings."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


class AgencyAuthorityAuditTests(unittest.TestCase):
    def test_emergency_authority_requires_agent_of_relevant_principal(self):
        facts = {"emergency_exists": True,
                 "act_for_purpose_of_protecting_principal_from_loss": True,
                 "act_would_be_done_by_ordinarily_prudent_person_in_similar_circumstances": True}
        self.assertEqual(analyze(facts, section="123")["condition_indicator"], "unknown")
        self.assertEqual(analyze({**facts, "actor_is_agent_of_principal": False}, section="123")["condition_indicator"], "not_matched")
        self.assertEqual(analyze({**facts, "actor_is_agent_of_principal": True}, section="123")["condition_indicator"], "asserted_match")
        self.assertIn("does not automatically supply agency status", available_rules()["123"]["limitations"])
        self.assertIn("not determined", analyze(facts, section="123")["summary"])

    def test_express_and_implied_branch_indicators_are_independent(self):
        key1 = "authority_given_by_spoken_or_written_words"
        key2 = "authority_to_be_inferred_from_circumstances"
        for express, implied in itertools.product((True, False, None), repeat=2):
            with self.subTest(express=express, implied=implied):
                report = analyze({key1: express, key2: implied}, section="121(2)")
                indicator = {True: "asserted_match", False: "not_matched", None: "unknown"}
                branches = {b["id"]: b for b in report["branch_indicators"]}
                self.assertEqual(branches["express_authority"]["indicator"], indicator[express])
                self.assertEqual(branches["implied_authority"]["indicator"], indicator[implied])
                parent = True if express is True or implied is True else None if express is None or implied is None else False
                self.assertEqual(report["condition_indicator"], indicator[parent])
                self.assertIn("not verified facts", report["branch_notice"])

    def test_ratification_restrictions_separate_damage_and_interest(self):
        base = {"act_done_on_behalf_of_person_without_authority": True,
                "ratification_of_act_in_question": True}
        report = analyze({**base, "act_if_authorised_would_subject_third_person_to_damages": True,
                          "act_if_authorised_would_terminate_third_person_right_to_interest": False}, section="133")
        branches = {b["id"]: b for b in report["branch_indicators"]}
        self.assertEqual(branches["third_person_damages"]["indicator"], "asserted_match")
        self.assertEqual(branches["third_person_right_to_interest"]["indicator"], "not_matched")
        self.assertIn("shall not", branches["third_person_damages"]["source_effect_if_applicable"])
        self.assertIn("shall not", branches["third_person_right_to_interest"]["source_effect_if_applicable"])
        report = analyze({**base, "act_if_authorised_would_terminate_third_person_right_to_interest": True}, section="133")
        branches = {b["id"]: b["indicator"] for b in report["branch_indicators"]}
        self.assertEqual(branches, {"third_person_damages": "unknown", "third_person_right_to_interest": "asserted_match"})
        self.assertIn("right to interest", report["rule"]["limitations"])
        self.assertIn("not determined", report["summary"])

    def test_127_and_129_preserve_source_wording_and_caveats(self):
        rules = available_rules()
        self.assertIn("not a sub-agent of the principal", rules["127"]["possible_consequence"])
        self.assertIn("appointing agent", rules["127"]["limitations"])
        self.assertIn("construction requires legal review", rules["129(1)"]["limitations"])
        facts = {"act_done_by_person_on_behalf_of_another": True,
                 "act_done_without_other_person_knowledge": False,
                 "act_done_without_other_person_authority": True}
        self.assertEqual(analyze(facts, section="129(1)")["condition_indicator"], "asserted_match")

    def test_cli_does_not_infer_agency_status(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"emergency_exists": True,
                "act_for_purpose_of_protecting_principal_from_loss": True,
                "act_would_be_done_by_ordinarily_prudent_person_in_similar_circumstances": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "123", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["condition_indicator"], "unknown")
            self.assertTrue(any(c["key"] == "actor_is_agent_of_principal" and c["status"] == "unknown" for c in report["checks"]))


if __name__ == "__main__":
    unittest.main()
