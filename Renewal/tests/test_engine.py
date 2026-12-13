import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import Engine, lines, amount, when
from starter import TABLES, read


class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = ROOT / 'data/1000/renewal'
        cls.base = {name: list(read(folder, name)) for name in TABLES}
        cls.questions = list(read(folder, 'questions'))
        cls.opening = next(q for q in cls.questions if q['id'] == 'x29e267e6f08b')

    def setUp(self):
        self.engine = Engine(copy.deepcopy(self.base))
        self.q = dict(self.opening)

    def at(self, stamp):
        self.q['at'] = '2026-12-14T' + stamp + '+05:30'
        return self.engine.answer(self.q)

    def test_opening_evidence_and_arithmetic(self):
        a = self.at('16:12')
        self.assertEqual(a['agreement']['source'], 'xe0bab9171b00')
        self.assertEqual(a['agreement']['original'], 4800000)
        self.assertEqual(a['agreement']['current'], 5280000)
        self.assertEqual(a['price']['annual'], 5808000)
        self.assertEqual(a['price']['increase'], 528000)
        self.assertEqual(a['price']['bps'], 1000)
        self.assertEqual(a['followup']['state'], 'overdue')
        self.assertIsNone(a['followup']['receipt'])

    def test_repeated_request_is_identical(self):
        self.assertEqual(self.engine.answer(self.q), self.engine.answer(self.q))

    def test_indexed_equals_scan_for_every_pilot_question(self):
        scan = Engine(self.base, indexed=False)
        for q in self.questions:
            self.assertEqual(self.engine.answer(q), scan.answer(q), q['id'])

    def test_access_revocation_at_instant(self):
        row = dict(id='test-revoke', org=self.q['org'],
                   room=self.engine.row('tasks', self.q['org'], self.q['task'])['room'],
                   viewer=self.q['viewer'], at=self.q['at'], state='revoke')
        self.engine.apply_event('access', row)
        self.assertEqual(self.engine.answer(self.q), dict.fromkeys(
            ('agreement', 'price', 'approval', 'followup', 'next')))

    def test_future_record_does_not_change_past(self):
        before = self.engine.answer(self.q)
        room = self.engine.row('tasks', self.q['org'], self.q['task'])['room']
        self.engine.apply_event('chat', dict(id='future-pause', org=self.q['org'], room=room,
            at='2026-12-14T16:13+05:30', writer=before['approval']['policy'],
            link=self.q['task'], text='Pause supplier contact'))
        self.assertEqual(self.engine.answer(self.q), before)

    def test_duplicate_replay_and_out_of_order_access(self):
        room = self.engine.row('tasks', self.q['org'], self.q['task'])['room']
        event = dict(id='new-grant', org=self.q['org'], room=room,
                     at='2026-12-14T15:00+05:30', viewer=self.q['viewer'], state='grant')
        before = self.engine.answer(self.q)
        self.assertTrue(self.engine.apply_event('access', event))
        self.assertFalse(self.engine.apply_event('access', dict(event)))
        self.assertEqual(self.engine.answer(self.q), before)

    def test_new_quote_revision_and_wrong_supplier(self):
        before = self.engine.answer(self.q)
        doc = copy.deepcopy(self.engine.row('documents', self.q['org'], before['price']['quote']))
        doc.update(id='new-offer', revision=99, at=self.q['at'], effective=self.q['at'])
        self.engine.apply_event('documents', doc)
        self.assertEqual(self.engine.answer(self.q)['price']['quote'], before['price']['quote'])
        mail = dict(id='wrong-mail', org=self.q['org'], room=doc['room'], at=self.q['at'],
                    thread='synthetic', sender='wrong@example.org', to='buyer@example.org',
                    subject='Offer', body='Offer', delivery='received', files=[doc['id']])
        self.engine.apply_event('mail', mail)
        self.assertEqual(self.engine.answer(self.q)['price']['quote'], before['price']['quote'])
        mail['sender'] = 'kavya.rao@copperleaf.example'
        self.engine.apply_event('mail', mail)
        self.assertEqual(self.engine.answer(self.q)['price']['quote'], doc['id'])

    def test_quote_withdrawal_is_exclusive(self):
        before = self.engine.answer(self.q)
        doc = copy.deepcopy(self.engine.row('documents', self.q['org'], before['price']['quote']))
        doc['access_ends'] = self.q['at']
        self.engine.apply_event('documents', doc)
        self.assertNotEqual(self.engine.answer(self.q)['price']['quote'], doc['id'])

    def test_signed_amendment_and_temporal_boundary(self):
        before = self.engine.answer(self.q)
        source = before['agreement']['source']
        room = self.engine.row('tasks', self.q['org'], self.q['task'])['room']
        doc = dict(id='synthetic-rider', org=self.q['org'], room=room, at=self.q['at'],
                   kind='amendment', title='Rider', author=None, docket='test', parent=source,
                   status='signed', effective=self.q['at'], series='Z',
                   text='Service credit | INR 1,000 | month')
        self.engine.apply_event('documents', doc)
        after = self.engine.answer(self.q)
        self.assertEqual(after['agreement']['current'], before['agreement']['current'] - 12000)
        self.q['at'] = '2026-12-14T16:11+05:30'
        self.assertEqual(self.engine.answer(self.q)['agreement']['current'],
                         before['agreement']['current'])

    def test_failed_delivery_and_valid_delivery(self):
        before = self.engine.answer(self.q)
        task = self.engine.row('tasks', self.q['org'], self.q['task'])
        owner = self.engine.row('staff', self.q['org'], before['followup']['owner'])
        mail = dict(id='synthetic-delivery', org=self.q['org'], room=task['room'],
                    at='2026-12-14T16:10+05:30', thread='new-thread',
                    sender=owner['email'], to=before['agreement']['desk'], subject='Hold',
                    body='HOLD ' + before['agreement']['lot'] + ' / Night shift',
                    delivery='failed', files=[])
        self.engine.apply_event('mail', mail)
        self.assertIsNone(self.engine.answer(self.q)['followup']['receipt'])
        mail['delivery'] = 'delivered'
        self.engine.apply_event('mail', mail)
        after = self.engine.answer(self.q)
        self.assertEqual(after['followup']['receipt'], mail['id'])
        self.assertEqual(after['followup']['state'], 'late')
        self.assertEqual(after['next']['action'], 'closed')

    def test_money_terms(self):
        parts = lines('Fleet | INR 1,00,000 | year\nDispatch | INR 5,000 | month\n'
                      'Mobilisation | INR 20,000 | once')
        self.assertEqual(amount(parts, 'fleet'), 100000)
        self.assertEqual(amount(parts, 'dispatch'), 60000)
        self.assertEqual(amount(parts, 'mobilisation'), 0)

    def test_correct_vp_pause_and_resume(self):
        before = self.engine.answer(self.q)
        policy = self.engine.row('policy', self.q['org'], before['approval']['policy'])
        room = self.engine.row('tasks', self.q['org'], self.q['task'])['room']
        pause = dict(id='new-pause', org=self.q['org'], room=room, at=self.q['at'],
                     writer=policy['vp'], link=self.q['task'], text='Pause supplier contact now')
        self.engine.apply_event('chat', pause)
        self.assertEqual(self.engine.answer(self.q)['next']['action'], 'pause_contact')
        resume = dict(pause, id='new-resume', at='2026-12-14T16:13+05:30',
                      text='Resume supplier contact')
        self.engine.apply_event('chat', resume)
        self.q['at'] = resume['at']
        self.assertFalse(self.engine.answer(self.q)['approval']['paused'])

    def test_policy_update_changes_officers_and_limits(self):
        before = self.engine.answer(self.q)
        policy = copy.deepcopy(self.engine.row('policy', self.q['org'],
                                                before['approval']['policy']))
        policy.update(id='new-policy', at=self.q['at'], max_bps=1000,
                      year_one_limit=before['price']['year_one'])
        self.engine.apply_event('policy', policy)
        after = self.engine.answer(self.q)
        self.assertEqual(after['approval']['policy'], policy['id'])
        self.assertFalse(after['approval']['over_limit'])
        policy.update(max_bps=999)
        self.engine.apply_event('policy', policy)
        self.assertTrue(self.engine.answer(self.q)['approval']['over_limit'])

    def test_cutoff_excludes_delivery_at_instant(self):
        before = self.engine.answer(self.q)
        task = self.engine.row('tasks', self.q['org'], self.q['task'])
        actual = copy.deepcopy(self.engine.row('mail', self.q['org'], 'x1621e74b446a'))
        actual['delivery'] = 'failed'
        self.engine.apply_event('mail', actual)
        owner_id, _ = self.engine.owner_at(task,
            self.engine.room('handoffs', self.q['org'], task['room']),
            when(before['agreement']['cutoff']))
        owner = self.engine.row('staff', self.q['org'], owner_id)
        mail = dict(id='at-cutoff', org=self.q['org'], room=task['room'],
                    at=before['agreement']['cutoff'], thread='cutoff-thread',
                    sender=owner['email'], to=before['agreement']['desk'], subject='Hold',
                    body='HOLD ' + before['agreement']['lot'] + ' / Night shift',
                    delivery='delivered', files=[])
        self.engine.apply_event('mail', mail)
        self.q['at'] = before['agreement']['cutoff']
        after = self.engine.answer(self.q)
        self.assertIsNone(after['followup']['receipt'])
        self.assertEqual(after['followup']['state'], 'expired')
        self.assertEqual(after['next']['action'], 'escalate')


if __name__ == '__main__':
    unittest.main()
