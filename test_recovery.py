import unittest
from recovery import compare

class RecoveryTests(unittest.TestCase):
    def test_no_faster_than_repair(self):
        r=compare(4555,30,35,160,200)
        self.assertEqual(r['net'],-200)
        self.assertEqual(r['before_pct'],r['after_pct'])

    def test_switch_charge(self):
        r=compare(4555,30,10,160,200)
        self.assertEqual(r['savings']-200,r['net'])
