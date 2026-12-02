"""Software consistency checks only; these tests do not establish legal accuracy."""
import copy
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from contract_reasoner import local_audit as audit


def fixture():
    entry = {'section': '1', 'citation': 'test', 'source': 'https://example.org/test',
             'version_date': '2023-12-31', 'formalized_subsections': ['1(1)'],
             'definition_checklists': []}
    rule = {'citation': 'test', 'elements': {'a': 'A', 'b': 'B'},
            'condition': {'all': ['a', 'b']}, 'limitations': 'Not legal advice',
            'branches': [{'id': 'x', 'condition': 'a', 'source_effect_if_applicable': 'test'}],
            'conflicts': [['a', 'b']]}
    return [entry], {'1(1)': rule}, {}


class LocalAuditTests(unittest.TestCase):
    def test_real_data_and_determinism(self):
        first = audit.run_audit(8)
        second = audit.run_audit(8)
        self.assertEqual(first, second)
        self.assertEqual(first['tasks_attempted'], first['sections_indexed'] * len(audit.ROLES))
        self.assertEqual(first['tasks_completed'] + first['tasks_failed'], first['tasks_attempted'])
        self.assertEqual(first['referenced_registered_rules'], 318)
        self.assertEqual(first['referenced_registered_definitions'], 37)
        self.assertEqual(first['paraphrased_only_terms'], 1)
        self.assertEqual(first['findings_count'], 0)

    def test_bad_data_is_reported_and_orphans_are_not_counted_as_referenced(self):
        index, rules, definitions = fixture()
        rules['1(1)'].update(condition={'all': ['unknown']}, limitations='',
                             branches=[{'id': 'x', 'condition': 'a'}, {'id': 'x', 'condition': 'a'}],
                             conflicts=[['a', 'missing']])
        rules['orphan'] = copy.deepcopy(rules['1(1)'])
        index[0]['formalized_subsections'].append('1(2)')
        report = audit.run_audit(2, index, rules, definitions)
        codes = {x['code'] for x in report['sections'][0]['findings'] + report['global_findings']}
        self.assertTrue({'missing_rule', 'element_condition_mismatch', 'missing_limitations',
                         'missing_branch_effect', 'duplicate_branch_id', 'invalid_conflict_reference',
                         'unindexed_rule'} <= codes)
        self.assertEqual(report['referenced_registered_rules'], 1)
        self.assertEqual(report['registered_rule_count'], 2)

    def test_failed_role_is_not_counted_as_completed(self):
        index, rules, definitions = fixture()
        original = audit.audit_role
        def role(role_name, *args):
            if role_name == 'conditions':
                raise RuntimeError('PRIVATE')
            return original(role_name, *args)
        with patch.object(audit, 'audit_role', side_effect=role):
            report = audit.run_audit(2, index, rules, definitions)
        self.assertEqual((report['tasks_attempted'], report['tasks_completed'], report['tasks_failed']), (5, 4, 1))
        self.assertIn('role_execution_failed', json.dumps(report))
        self.assertNotIn('PRIVATE', json.dumps(report))

    def test_worker_limits(self):
        for value in (0, 201, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                audit.run_audit(value)

    def test_cli_locks_and_preserves_report_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            report = path / 'local-audit.json'
            report.write_text('original')
            with (path / '.local-audit.lock').open('w') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                result = subprocess.run([sys.executable, '-m', 'contract_reasoner.local_audit', '--output', directory],
                                        capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report.read_text(), 'original')
            with patch.object(audit, 'run_audit', side_effect=ValueError('failure')):
                self.assertEqual(audit.main(['--output', directory]), 2)
            self.assertEqual(report.read_text(), 'original')
            self.assertEqual(audit.main(['--output', directory, '--workers', '2']), 0)
            self.assertEqual(json.loads(report.read_text())['schema'], 'contract-local-audit-v1')

    def test_atomic_replace_failure_leaves_old_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / 'local-audit.json'
            report.write_text('old')
            with patch('contract_reasoner.case_pipeline.os.replace', side_effect=OSError('failure')):
                self.assertEqual(audit.main(['--output', directory]), 2)
            self.assertEqual(report.read_text(), 'old')
            self.assertEqual(sorted(p.name for p in Path(directory).iterdir()), ['.local-audit.lock', 'local-audit.json'])


if __name__ == '__main__':
    unittest.main()
