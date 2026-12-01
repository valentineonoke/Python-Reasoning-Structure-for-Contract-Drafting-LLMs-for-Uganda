"""Definition clause issue checks and conservative inventory classifications."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from contract_reasoner.coverage import section_index
from contract_reasoner.definition_checks import analyze_definition, available_definition_checks
from contract_reasoner.provision_index import provision_status


class DefinitionChecksTests(unittest.TestCase):
    def test_first_alternative_and_three_valued_logic(self):
        key = "positive_assertion_unwarranted_by_makers_information"
        false = "assertion_not_true"
        belief = "maker_believes_untrue_assertion_to_be_true"
        def check(facts):
            return analyze_definition(facts, "misrepresentation(a)")["condition_indicator"]
        self.assertEqual(check({}), "unknown")
        self.assertEqual(check({key: True}), "asserted_match")
        self.assertEqual(check({key: False, false: True}), "unknown")
        self.assertEqual(check({key: False, false: True, belief: True}), "asserted_match")
        self.assertEqual(check({key: False, false: False}), "not_matched")

    def test_b_requires_non_deception_and_causal_advantage(self):
        facts = {key: True for key in available_definition_checks()["misrepresentation(b)"]["elements"]}
        self.assertEqual(analyze_definition(facts, "misrepresentation(b)")["condition_indicator"], "asserted_match")
        facts["advantage_gained_by_misleading"] = False
        self.assertEqual(analyze_definition(facts, "misrepresentation(b)")["condition_indicator"], "not_matched")
        del facts["advantage_gained_by_misleading"]
        self.assertEqual(analyze_definition(facts, "misrepresentation(b)")["condition_indicator"], "unknown")

    def test_c_never_requires_innocence(self):
        facts = {k: True for k in available_definition_checks()["misrepresentation(c)"]["elements"]}
        self.assertEqual(len(facts), 2)
        self.assertEqual(analyze_definition(facts, "misrepresentation(c)")["condition_indicator"], "asserted_match")

    def test_provenance_validation_and_non_interchangeability(self):
        for check in available_definition_checks().values():
            self.assertEqual(check["section"], "1")
            self.assertIn("Cap. 284, s. 1, definition of misrepresentation", check["citation"])
            self.assertEqual(check["review_status"], "unreviewed_partial_checklist")
        with self.assertRaises(ValueError):
            available_definition_checks("2010-05-28")
        with self.assertRaises(ValueError):
            analyze_definition({"assertion_not_true": 1}, "misrepresentation(a)")
        with self.assertRaises(ValueError):
            analyze_definition({"wrong": True}, "misrepresentation(a)")
        with self.assertRaises(ValueError):
            analyze_definition({}, "1(a)")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            facts = Path(directory) / "facts.json"
            facts.write_text('{"party_to_agreement_mistaken_as_to_substance_of_subject": true, "conduct_caused_party_to_make_mistake": true}')
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze-definition", "--check", "misrepresentation(c)", "--facts", str(facts)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["condition_indicator"], "asserted_match")

    def test_parent_and_definition_inventory(self):
        sections = section_index()
        for number in (1, 67, 87, 117):
            item = sections[number - 1]["provision_inventory"]["provisions"][0]
            self.assertEqual(item["status"], "definitions_partially_formalized" if number == 1 else "definitions_paraphrased_only")
            self.assertIsNone(item["checklist"])
        self.assertEqual(len(sections[0]["definition_checklists"]), 3)
        for number, parent in ((3, "3(2)"), (3, "3(3)"), (21, "21(2)"), (21, "21(2)(a)"), (68, "68"), (109, "109"), (112, "112(1)")):
            inventory = sections[number - 1]["provision_inventory"]["provisions"]
            item = next(i for i in inventory if i["provision"] == parent)
            self.assertEqual(item["status"], "structural_parent_with_child_checklists")
            self.assertIsNone(item["checklist"])
            self.assertTrue(item["child_checklists"])
        item = next(i for i in provision_status(3, {"3(2)(a)"})["provisions"] if i["provision"] == "3(2)")
        self.assertEqual(item["status"], "indexed_only")


if __name__ == "__main__":
    unittest.main()
