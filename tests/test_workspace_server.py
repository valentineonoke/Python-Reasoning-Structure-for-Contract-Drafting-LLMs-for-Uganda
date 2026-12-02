"""Integration tests use synthetic metadata and a plan-only local worker."""
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from contract_reasoner import workspace_server as ws


class WorkspaceServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.catalog = self.base / 'catalog.json'
        self.root = self.base / 'input'
        self.output = self.base / 'output'
        ws.initialize_paths(self.catalog, self.root, self.output)

    def runner(self, **kwargs):
        return ws.AutoRunner(self.catalog, self.root, self.output, **kwargs)

    def test_initialization_creates_disabled_template_and_does_not_overwrite(self):
        initial = json.loads(self.catalog.read_text())
        self.assertTrue(all(act['enabled'] is False for act in initial['acts']))
        self.catalog.write_text('{"custom": true}')
        ws.initialize_paths(self.catalog, self.root, self.output)
        self.assertEqual(self.catalog.read_text(), '{"custom": true}')

    def test_plan_only_cycle_runs_real_child_and_reports_zero_requests(self):
        runner = self.runner(workers=200, max_requests=200)
        self.assertNotIn('--allow-send-data', runner.command())
        runner.cycle()
        snapshot = runner.snapshot()
        self.assertEqual(snapshot['phase'], 'waiting')
        self.assertEqual(snapshot['cycles'], 1)
        self.assertEqual(snapshot['exit_code'], 0)
        self.assertTrue(snapshot['queue_fresh'])
        self.assertFalse(snapshot['sending_enabled'])
        self.assertEqual(snapshot['queue']['requests_attempted'], 0)
        self.assertEqual(snapshot['queue']['acts'], [])
        self.assertEqual(snapshot['local_audit']['phase'], 'complete')
        self.assertEqual(snapshot['local_audit']['summary']['tasks_completed'], 855)
        self.assertEqual(snapshot['local_audit']['summary']['tasks_failed'], 0)
        self.assertNotIn('sections', snapshot['local_audit']['summary'])
        self.assertEqual(snapshot['workers_limit'], 200)
        self.assertEqual(len(snapshot['roles']), 6)
        self.assertEqual(len(snapshot['catalog']['acts']), 2)
        self.assertTrue((self.output / 'workforce-queue.json').exists())

    def test_enabled_synthetic_catalog_is_planned_without_transmission(self):
        self.root.joinpath('fiction.txt').write_text('PRIVATE SYNTHETIC SOURCE')
        self.catalog.write_text(json.dumps({'schema': 'contract-act-catalog-v1', 'acts': [{
            'enabled': True, 'id': 'fiction', 'title': 'Fictional Act', 'citation': 'TEST',
            'jurisdiction': 'Fictionland', 'version_date': '2023-12-31', 'roles': ['source_audit', 'drafting'],
            'provisions': [{'id': 'p1', 'label': 's. 1', 'text_path': 'fiction.txt',
                'source_url': 'https://example.org/synthetic', 'rights_confirmed': True,
                'ai_input_permitted': True, 'rights_note': 'Synthetic input'}]}]}))
        runner = self.runner(workers=200, max_requests=200)
        runner.cycle()
        result = runner.snapshot()
        self.assertTrue(result['queue_fresh'])
        self.assertEqual(result['queue']['requests_attempted'], 0)
        self.assertEqual(result['queue']['acts'][0]['pending'], 2)
        self.assertEqual(result['queue']['acts'][0]['status'], 'pending')
        self.assertNotIn('PRIVATE SYNTHETIC SOURCE', json.dumps(result))
        self.assertFalse((self.output / 'drafts').exists())

    def test_error_does_not_present_previous_queue_as_current(self):
        runner = self.runner()
        runner.cycle()
        self.catalog.write_text('{bad json')
        runner.cycle()
        snapshot = runner.snapshot()
        self.assertEqual(snapshot['phase'], 'error')
        self.assertFalse(snapshot['queue_fresh'])
        self.assertIsNotNone(snapshot['queue'])
        self.assertEqual(snapshot['catalog']['state'], 'unreadable')
        self.assertNotIn('bad json', json.dumps(snapshot))

    def test_catalog_summary_omits_private_values_and_limits_metadata(self):
        self.catalog.write_text(json.dumps({'schema': 'contract-act-catalog-v1', 'acts': [{
            'enabled': False, 'id': 'example', 'title': '<script>alert(1)</script>',
            'citation': 'X' * 1000, 'version_date': '2023-12-31',
            'provisions': [{'text_path': 'PRIVATE_PATH', 'rights_note': 'PRIVATE_NOTE'}]}]}))
        result = ws.catalog_preview(self.catalog)
        self.assertEqual(result['state'], 'available')
        self.assertEqual(len(result['acts'][0]['citation']), 200)
        self.assertNotIn('PRIVATE_PATH', json.dumps(result))
        self.assertNotIn('PRIVATE_NOTE', json.dumps(result))
        self.assertIn('textContent', (ws.ASSETS / 'app.js').read_text())
        self.assertNotIn('innerHTML', (ws.ASSETS / 'app.js').read_text())

    def test_opt_in_only_from_startup_flag_and_input_limits(self):
        self.assertIn('--allow-send-data', self.runner(allow_send_data=True).command())
        self.assertFalse(self.runner().snapshot()['sending_enabled'])
        for kwargs in ({'workers': 0}, {'workers': 201}, {'max_requests': 5001}, {'poll': 59}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.runner(**kwargs)

    def test_runner_thread_starts_automatically_and_stops(self):
        runner = self.runner()
        runner.start()
        deadline = time.monotonic() + 5
        while runner.snapshot()['cycles'] == 0 and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertEqual(runner.snapshot()['phase'], 'waiting')
        runner.stop()
        self.assertEqual(runner.snapshot()['phase'], 'stopped')
        self.assertFalse(runner.thread.is_alive())

    def test_read_only_http_and_no_source_file_route(self):
        runner = self.runner()
        runner.cycle()
        secret = self.root / 'secret.txt'
        secret.write_text('SENSITIVE_SOURCE_TEXT')
        server = ws.WorkspaceHTTPServer(('127.0.0.1', 0), runner)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 2)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f'http://127.0.0.1:{server.server_port}'
        with urlopen(base + '/') as response:
            self.assertEqual(response.status, 200)
            self.assertIn('Research in motion', response.read().decode())
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertIn("script-src 'self'", response.headers['Content-Security-Policy'])
            self.assertNotIn('X-Frame-Options', response.headers)
        with urlopen(Request(base + '/', method='HEAD')) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.read(), b'')
        for path in ('/styles.css', '/app.js', '/api/status'):
            with self.subTest(path=path), urlopen(base + path) as response:
                body = response.read().decode()
                self.assertNotIn('SENSITIVE_SOURCE_TEXT', body)
                self.assertEqual(response.status, 200)
        for path in ('/data/secret.txt', '/../../data/secret.txt', '/api/drafts'):
            with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                urlopen(base + path)
            self.assertEqual(error.exception.code, 404)
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(base + '/api/status', method='POST', data=b'{}'))
        self.assertEqual(error.exception.code, 405)

    def test_local_summary_is_a_whitelist(self):
        result = {'schema': 'contract-local-audit-v1', 'tasks_attempted': 1, 'tasks_completed': 1,
                  'tasks_failed': 0, 'sections_indexed': 1, 'referenced_registered_rules': 1,
                  'referenced_registered_definitions': 0, 'indexed_only_provisions': 0,
                  'paraphrased_only_terms': 0, 'findings_count': 0, 'scope': 'SECRET', 'sections': ['SECRET']}
        self.assertNotIn('SECRET', json.dumps(ws.summarize_local_audit(result)))
        result['tasks_failed'] = True
        self.assertIsNone(ws.summarize_local_audit(result))

    def test_provider_readiness_is_syntax_only_and_never_reveals_values(self):
        cases = [({}, 'missing_endpoint_and_model'),
                 ({'AUTO_CONTINUE_ENDPOINT': 'https://example.org/private'}, 'missing_model'),
                 ({'AUTO_CONTINUE_MODEL': 'secret-model'}, 'missing_endpoint'),
                 ({'AUTO_CONTINUE_ENDPOINT': 'http://example.org/private', 'AUTO_CONTINUE_MODEL': 'secret-model'}, 'invalid'),
                 ({'AUTO_CONTINUE_ENDPOINT': 'https://example.org/private', 'AUTO_CONTINUE_MODEL': 'secret-model',
                   'LLM_API_KEY': 'secret-key'}, 'configured_unverified')]
        for environ, expected in cases:
            with self.subTest(expected=expected), patch.dict(ws.os.environ, environ, clear=True):
                snapshot = self.runner().snapshot()
                self.assertEqual(snapshot['provider_configuration'], expected)
                self.assertNotIn('secret-model', json.dumps(snapshot))
                self.assertNotIn('secret-key', json.dumps(snapshot))
                self.assertNotIn('example.org/private', json.dumps(snapshot))

    def test_queue_summary_is_a_whitelist(self):
        result = {'schema': 'contract-act-workforce-queue-v1', 'requests_attempted': 1,
                  'acts': [{'act': {'id': 'a', 'title': 'A', 'citation': 'C', 'version_date': '2023-12-31', 'secret': 'hidden'},
                            'tasks': 1, 'draft_created': 0, 'errors': 0, 'invalid_artifacts': 0,
                            'pending': 1, 'status': 'pending', 'items': [{'secret': 'hidden'}]}]}
        safe = ws.summarize_queue(result)
        self.assertNotIn('hidden', json.dumps(safe))
        self.assertEqual(safe['acts'][0]['pending'], 1)
        result['acts'][0]['pending'] = True
        self.assertIsNone(ws.summarize_queue(result))


if __name__ == '__main__':
    unittest.main()
