"""Source-audit checks of delay and appropriation; not legal conclusions."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from contract_reasoner.reasoning import analyze, available_rules


INDICATOR = {True: "asserted_match", False: "not_matched", None: "unknown"}


def both(a, b):
    return False if a is False or b is False else None if a is None or b is None else True


class ReciprocalEffectsAuditTests(unittest.TestCase):
    def test_delay_nonvoidability_and_loss_branches_are_distinct(self):
        key = "parties_did_not_intend_time_to_be_of_essence"
        loss = "promisee_suffered_loss_occasioned_by_failure"
        fixed = {"promise_to_perform_by_specified_time": True, "failed_to_perform_on_time": True}
        for intention, damage in itertools.product((True, False, None), repeat=2):
            with self.subTest(intention=intention, damage=damage):
                report = analyze({**fixed, key: intention, loss: damage}, section="46(2)")
                branches = {b["id"]: b for b in report["branch_indicators"]}
                self.assertEqual(report["condition_indicator"], INDICATOR[intention])
                self.assertEqual(branches["non_voidability_by_failure"]["indicator"], INDICATOR[intention])
                self.assertEqual(branches["loss_compensation"]["indicator"], INDICATOR[both(intention, damage)])
                self.assertIn("not determined", report["summary"])
                self.assertIn("not verified facts", report["branch_notice"])
        report = analyze({**fixed, key: True}, section="46(2)")
        self.assertIn("does not become voidable by the failure", report["rule"]["possible_consequence"])
        self.assertIn("other grounds", report["rule"]["limitations"])

    def test_late_acceptance_does_not_imply_notice_or_compensation(self):
        base = {"contract_voidable_for_failure_at_agreed_time": True,
                "promisee_accepted_performance_at_other_time": True}
        report = analyze(base, section="46(3)")
        self.assertEqual(report["condition_indicator"], "unknown")
        self.assertIn("shall not claim compensation", report["rule"]["possible_consequence"])
        self.assertEqual(analyze({**base, "no_notice_of_intention_to_claim_when_accepting": True}, section="46(3)")["condition_indicator"], "asserted_match")
        self.assertEqual(analyze({**base, "notice_of_intention_to_claim_given_at_acceptance": True}, section="46(4)")["condition_indicator"], "asserted_match")
        self.assertIn("does not itself establish a claim", available_rules()["46(4)"]["limitations"])

    def test_appropriation_requires_payment_context(self):
        no_appropriation = {"neither_party_made_appropriation": True}
        for section in ("49(1)", "49(2)"):
            base = {**no_appropriation, **({"debts_of_equal_standing": True} if section == "49(2)" else {})}
            with self.subTest(section=section):
                self.assertEqual(analyze(base, section=section)["condition_indicator"], "unknown")
                self.assertEqual(analyze({**base, "payment_exists_to_be_applied": False}, section=section)["condition_indicator"], "not_matched")
                self.assertEqual(analyze({**base, "payment_exists_to_be_applied": True}, section=section)["condition_indicator"], "asserted_match")
                self.assertIn("not determined", analyze(base, section=section)["summary"])
        self.assertIn("does not repeat it", available_rules()["49(2)"]["limitations"])
        self.assertIn("typographical errors", available_rules()["49(1)"]["limitations"])

    def test_rescission_and_agreement_effect_wording(self):
        self.assertIn("original contract need not be performed", available_rules()["50"]["possible_consequence"])
        report = analyze({"contract_voidable_at_rescinding_persons_option": True, "entitled_person_rescinded": True}, section="52(1)")
        self.assertEqual(report["condition_indicator"], "asserted_match")
        self.assertIn("other party need not perform", report["rule"]["possible_consequence"])
        self.assertIn("52(2)", report["rule"]["limitations"])

    def test_cli_preserves_unknown_loss(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "facts.json"
            path.write_text(json.dumps({"promise_to_perform_by_specified_time": True,
                "failed_to_perform_on_time": True, "parties_did_not_intend_time_to_be_of_essence": True}))
            proc = subprocess.run([sys.executable, "-m", "contract_reasoner", "analyze", "--rule", "46(2)", "--facts", str(path)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual({b["id"]: b["indicator"] for b in report["branch_indicators"]},
                             {"non_voidability_by_failure": "asserted_match", "loss_compensation": "unknown"})


if __name__ == "__main__":
    unittest.main()
