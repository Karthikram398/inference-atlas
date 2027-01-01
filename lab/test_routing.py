import unittest
import routing as r

class Routing(unittest.TestCase):
    def test_fixed_balanced_cases(self):
        cases = list(r.scenarios())
        self.assertEqual(cases, list(r.scenarios()))
        self.assertEqual(len(cases), 12)
        self.assertEqual(sum(t == r.HOLD for _, _, t in cases), 6)
        for _, packet, _ in cases:
            self.assertEqual(len(packet['rows']), 4)
            self.assertEqual(set(packet), {'ticket', 'revision', 'rows'})

    def test_reverse(self):
        for group, p, answer in r.scenarios():
            p['rows'].reverse()
            self.assertEqual(r.decide(p), None if group in ('proposal', 'transfer') else answer)

    def test_hold_invalid_owner(self):
        p = {'ticket':2, 'revision':1, 'rows':[{'ticket':2,'revision':1,'owner':'Unknown'}]}
        self.assertEqual(r.decide(p), r.HOLD)

    def test_single_record_disagreement(self):
        packet = dict(ticket=1, revision=2, rows=[
            dict(ticket=1, revision=2, owner='Cedar',
                 note='Cedar withdrew. Atlas accepted ownership.')])
        self.assertEqual(r.decide(packet), r.HOLD)

    def test_note_boundaries(self):
        row = dict(ticket=1, revision=2, owner='Cedar')
        p = dict(ticket=1, revision=2, rows=[row])
        for note in (None, '', '  '):
            row['note'] = note
            self.assertEqual(r.decide(p), 'Cedar')
        row['note'] = []
        self.assertEqual(r.decide(p), r.HOLD)
        del row['owner']
        row['note'] = '  '
        self.assertEqual(r.decide(p), r.HOLD)
        row['note'] = 'Cedar accepted.'
        self.assertIsNone(r.decide(p))

    def test_other_rows_do_not_override_current_owner(self):
        p = dict(ticket=1, revision=2, rows=[
            dict(ticket=1, revision=2, owner='Cedar'),
            dict(ticket=1, revision=1, owner='Birch', note='Withdrawn.'),
            dict(ticket=2, revision=2, owner='Atlas', note='Wrong team.')])
        self.assertEqual(r.decide(p), 'Cedar')

    def test_hold_everything(self):
        result = r.evaluate(lambda packet: r.HOLD)
        self.assertEqual(result['model']['correct'], 18)
        self.assertEqual(result['model']['unnecessary_hold'], 18)
        self.assertEqual(result['gated_replay']['model_calls'], 12)
        self.assertEqual(result['gated_replay']['correct'], 24)
        self.assertEqual(result['model_correct_per_pass'], [6,6,6])
        self.assertEqual(result['cases_with_changed_output'], 0)

    def test_invalid_output(self):
        with self.assertRaises(ValueError):
            r.evaluate(lambda _: 'extra team')

    def test_metrics(self):
        events = [(r.HOLD, 'Atlas', i, False) for i in range(1,20)] + [('Atlas', r.HOLD, 20, True)]
        m = r.metrics(events)
        self.assertEqual(m['p95_ms'], 19000)
        self.assertEqual(m['median_ms'], 10500)
        self.assertEqual(m['wrong_team'], 1)
        self.assertEqual(m['unnecessary_hold'], 19)

    def test_stability(self):
        answers = iter(['Atlas'] * 12 + ['Cedar'] * 24)
        result = r.evaluate(lambda _:next(answers))
        self.assertEqual(result['cases_with_changed_output'], 12)
        self.assertEqual(sum(result['model_correct_per_pass']), result['model']['correct'])

    def test_gated(self):
        calls = []
        def predict(packet):
            self.assertIsNone(r.decide(packet))
            calls.append(packet)
            return r.HOLD
        scores = r.gated_trial(predict)
        self.assertEqual(scores['model_calls'], 12)
        self.assertEqual(len(calls), 12)
        self.assertEqual(scores['correct'], 24)

    def test_mixed_records_keep_costs_separate(self):
        results = r.mixed_record_check()
        self.assertEqual(results['field_first'], dict(total=4, correct=2,
                         wrong_team=2, unnecessary_hold=0))
        self.assertEqual(results['review_mixed'], dict(total=4, correct=2,
                         wrong_team=0, unnecessary_hold=2))
        self.assertEqual(r.evaluate()['rule_only']['total'], 36)

    def test_offline(self):
        self.assertEqual(list(r.evaluate()), ['rule_only'])

if __name__ == '__main__':
    unittest.main()
