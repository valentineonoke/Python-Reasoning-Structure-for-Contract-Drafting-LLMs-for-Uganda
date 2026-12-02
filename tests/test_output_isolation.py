"""Caller-owned output cannot alter registered law models in later calls."""
import unittest

from contract_reasoner.definition_checks import analyze_definition
from contract_reasoner.reasoning import analyze, available_rules


class OutputIsolationTests(unittest.TestCase):
    def test_available_rules_are_deeply_detached_for_both_editions(self):
        for version, identifier in (("2023-12-31", "43"), ("2010-05-28", "10(1)")):
            with self.subTest(version=version):
                baseline = available_rules(version)[identifier]
                result = available_rules(version)[identifier]
                result["elements"].clear()
                if "condition" in result:
                    result["condition"]["all"].clear()
                result["citation"] = "changed"
                self.assertEqual(available_rules(version)[identifier], baseline)

    def test_analyze_does_not_expose_internal_rule_definition_or_act(self):
        for version, identifier in (("2023-12-31", "43"), ("2010-05-28", "10(1)")):
            with self.subTest(version=version):
                baseline = analyze({}, version, identifier)
                result = analyze({}, version, identifier)
                result["act"]["citation"] = "changed"
                result["rule"]["elements"].clear()
                if "condition" in result["rule"]:
                    result["rule"]["condition"]["all"].clear()
                result["definitions"]["acceptance"]["description"] = "changed"
                self.assertEqual(analyze({}, version, identifier), baseline)

    def test_definition_analysis_does_not_expose_internal_act_or_check(self):
        baseline = analyze_definition({}, "s117:agent")
        report = analyze_definition({}, "s117:agent")
        report["act"]["citation"] = "changed"
        report["definition_check"]["elements"].clear()
        report["definition_check"]["condition"]["any"].clear()
        self.assertEqual(analyze_definition({}, "s117:agent"), baseline)
        self.assertIn("Cap. 284", analyze({})["act"]["citation"])


if __name__ == "__main__":
    unittest.main()
