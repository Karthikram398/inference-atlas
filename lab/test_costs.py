from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
from pathlib import Path
import unittest

import costs

EXAMPLE = Path(__file__).with_name('costs.example.csv').read_text(encoding='utf8')
HEADER = EXAMPLE.splitlines()[0] + '\n'


class Costs(unittest.TestCase):
    def test_example_includes_cost_of_corrections(self):
        runs = costs.paired(StringIO(EXAMPLE))
        cloud, local = [costs.summary(r, 100, Decimal(20), Decimal(24)) for r in runs.values()]
        self.assertEqual((cloud['cash'], local['cash']), (34, 22))
        self.assertEqual((cloud['total'], local['total']), (54, 62))
        self.assertEqual(local['per_accepted'], Decimal('0.62'))
        self.assertEqual((local['first_ms'], local['elapsed_ms']), (500, 6000))
        self.assertEqual((local['edits'], local['fix_s']), (3, 90))

    def test_unstarted_timeouts_and_failures_are_costed(self):
        runs = costs.paired(StringIO(HEADER +
            'A,local,,30000,0,0,0,0.1,timeout\nA,cloud,1,2,3,0,0,0.2,rejected\n'))
        r = costs.summary(runs['local'], 100, Decimal(3), Decimal(0))
        self.assertEqual((r['starts'], r['accepted'], r['timeouts']), (0, 0, 1))
        self.assertIsNone(r['first_ms'])
        self.assertIsNone(r['per_accepted'])
        self.assertEqual(r['total'], 13)

    def test_pair_outcomes_and_anonymous_output(self):
        data = EXAMPLE.replace('A,', 'caseNotForExport,').replace('0.02,accepted', '0.02,rejected', 1)
        runs = costs.paired(StringIO(data))
        self.assertEqual(costs.summary(runs['local'], 100, Decimal(20), Decimal(24))['per_accepted'],
                         Decimal('0.93'))
        out = StringIO()
        with redirect_stdout(out):
            costs.report(runs, 100, (Decimal(20), Decimal(20)), Decimal(24))
        self.assertIn('Accepted only on cloud 1', out.getvalue())
        self.assertNotIn('caseNotForExport', out.getvalue())

    def test_refuses_bad_records(self):
        for bad in [HEADER, EXAMPLE.split('C,local')[0], EXAMPLE+EXAMPLE.splitlines()[1],
                    EXAMPLE.replace('case_id', 'file'), EXAMPLE.replace('800,', '80000,'),
                    EXAMPLE.replace('800,', ','), EXAMPLE.replace('1,30,', '0,30,'),
                    EXAMPLE.replace('1,30,', '0.5,30,'), EXAMPLE.replace('cloud', 'third'),
                    EXAMPLE.replace('0.14', ''), EXAMPLE.replace('accepted', 'pending')]:
            with self.assertRaises(ValueError):
                costs.paired(StringIO(bad))

    def test_invalid_costs_or_volumes(self):
        for value in ('-1', '1e5', '1.2.3', 'NaN', 'inf', '12345678901234567'):
            with self.assertRaises(ValueError):
                costs.number(value)
        for volume in (0, -2):
            with self.assertRaises(ValueError):
                costs.report({}, volume, (0, 0), 0)
