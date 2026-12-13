import unittest
from types import SimpleNamespace

from fastapi.testclient import TestClient

import product_api
from product_ai import ProseService


class FakeClient:
    def __init__(self, key, fail=False, text='A manager should review the verified status and next step.'):
        self.key, self.fail, self.text = key, fail, text
        self.prompts = []
        self.models = self

    def generate_content(self, model, contents, config):
        self.prompts.append(contents)
        if self.fail:
            raise RuntimeError('quota exhausted or invalid key')
        return SimpleNamespace(text=self.text,
            usage_metadata=SimpleNamespace(prompt_token_count=72, candidates_token_count=16))


class ProductTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(product_api.app)
        self.client.post('/api/simulation/reset')
        self.selection = {'dataset': 'pilot', 'question': 'x29e267e6f08b'}

    def tearDown(self):
        self.client.post('/api/simulation/reset')
        self.client.close()

    def test_api_decision_and_timeline(self):
        start = self.client.post('/api/decision', json=self.selection).json()
        self.assertTrue(start['authorized'])
        self.assertIsNone(start['decision']['followup']['receipt'])
        self.assertEqual(start['decision']['next']['action'], 'request_hold')
        timeline = self.client.get('/api/timeline', params=self.selection).json()
        self.assertEqual(len(timeline), 6)
        later = self.client.post('/api/decision', json={**self.selection,
            'question': 'x708fb3f590a1'}).json()
        self.assertEqual(later['decision']['followup']['receipt'], 'x1621e74b446a')
        self.assertEqual(later['decision']['next']['action'], 'closed')
        self.assertTrue(all(item['at'] <= start['question']['at']
                            for item in start['evidence']))

    def test_browser_cannot_claim_viewer(self):
        baseline = self.client.post('/api/decision', json=self.selection).json()
        claimed = self.client.post('/api/decision', json={**self.selection,
            'viewer': 'some-other-id', 'at': '2027-01-01T00:00+05:30'}).json()
        self.assertEqual(claimed, baseline)

    def test_revocation_and_reset(self):
        changed = self.client.post('/api/simulation', json={**self.selection,
            'event': 'access_revocation'}).json()
        self.assertIsNone(changed['before'])
        self.assertFalse(changed['after']['authorized'])
        self.assertTrue(all(v is None for v in changed['after']['decision'].values()))
        self.assertFalse(self.client.post('/api/explain', json=self.selection).json()['authorized'])
        self.client.post('/api/simulation/reset')
        self.assertTrue(self.client.post('/api/decision', json=self.selection).json()['authorized'])

    def test_duplicate_simulation_is_idempotent(self):
        result = self.client.post('/api/simulation', json={**self.selection,
            'event': 'duplicate_replay'}).json()
        self.assertFalse(result['applied'])
        self.assertEqual(result['before'], result['after'])

    def test_changed_quote_and_reset(self):
        before = self.client.post('/api/decision', json=self.selection).json()
        result = self.client.post('/api/simulation', json={**self.selection,
            'event': 'new_quote_revision'}).json()
        self.assertNotEqual(result['after']['decision']['price']['quote'],
                            before['decision']['price']['quote'])
        self.client.post('/api/simulation/reset')
        restored = self.client.post('/api/decision', json=self.selection).json()
        self.assertEqual(restored['decision']['price']['quote'],
                         before['decision']['price']['quote'])

    def test_all_live_update_templates(self):
        for event in ('withdraw_quote', 'finance_approval', 'vp_pause',
                      'accepted_handoff', 'valid_delivery'):
            with self.subTest(event=event):
                self.client.post('/api/simulation/reset')
                response = self.client.post('/api/simulation', json={**self.selection,
                    'event': event})
                self.assertEqual(response.status_code, 200, response.text)
                result = response.json()
                self.assertTrue(result['applied'])
                self.assertTrue(result['refreshed'])
                if event == 'valid_delivery':
                    self.assertEqual(result['after']['decision']['next']['action'], 'closed')
                if event == 'vp_pause':
                    self.assertTrue(result['after']['decision']['approval']['paused'])

    def test_security_demo(self):
        report = self.client.get('/api/security/demo', params=self.selection).json()
        self.assertTrue(all(value for key, value in report.items() if key != 'note'))

    def test_chat_is_deterministic_and_task_bound(self):
        response = self.client.post('/api/chat', json={**self.selection,
            'message': 'Why is the price increase 10%?'}).json()
        self.assertEqual(response['source'], 'verified_engine')
        self.assertIn('528,000', response['text'])

    def test_gemini_missing_key_falls_back(self):
        service = ProseService(config={'GEMINI_ENABLED': 'true', 'GEMINI_API_KEY': ''})
        result = service.explain('overdue', 'request_hold', False, False)
        self.assertEqual(result['source'], 'local_fallback')
        self.assertEqual(service.calls, 0)

    def test_gemini_cache_budget_and_sanitized_prompt(self):
        fake = FakeClient('test-key')
        service = ProseService(config={'GEMINI_ENABLED': 'true', 'GEMINI_API_KEY': 'test-key',
                                       'GEMINI_MAX_CALLS': '1'}, client_factory=lambda key: fake)
        first = service.explain('overdue', 'request_hold', False, False)
        second = service.explain('overdue', 'request_hold', False, False)
        third = service.explain('late', 'closed', True, False)
        self.assertEqual(first['source'], 'gemini')
        self.assertEqual(second['source'], 'gemini_cached')
        self.assertEqual(third['source'], 'local_fallback')
        self.assertEqual(service.calls, 1)
        self.assertEqual(service.input_tokens, 72)
        self.assertNotIn('x29e267e6f08b', fake.prompts[0])
        self.assertNotIn('Copperleaf', fake.prompts[0])
        self.assertNotIn('528000', fake.prompts[0])

    def test_gemini_quota_or_invalid_key_falls_back(self):
        fake = FakeClient('invalid', fail=True)
        service = ProseService(config={'GEMINI_ENABLED': 'true', 'GEMINI_API_KEY': 'invalid',
                                       'GEMINI_MAX_CALLS': '2'}, client_factory=lambda key: fake)
        result = service.explain('open', 'request_hold', False, False)
        self.assertEqual(result['source'], 'local_fallback')
        self.assertEqual(service.calls, 1)

    def test_gemini_rejects_fabricated_specifics(self):
        fake = FakeClient('test', text='The price is 528000 and it was approved.')
        service = ProseService(config={'GEMINI_ENABLED': 'true', 'GEMINI_API_KEY': 'test'},
                               client_factory=lambda key: fake)
        self.assertEqual(service.explain('overdue', 'request_hold', False, False)['source'],
                         'local_fallback')


if __name__ == '__main__':
    unittest.main()
