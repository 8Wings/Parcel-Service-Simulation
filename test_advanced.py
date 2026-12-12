import unittest
from unittest.mock import patch
from advanced import simulate_day, POLICIES

class LabTests(unittest.TestCase):
    def test_slot_released_on_completion(self):
        jobs=[(3,[('Shelve',1.25)]),(5,[('Shelve',1.25)])]
        log=[]
        with patch('advanced.random.Random.expovariate',side_effect=[1,1,2,2]):
            result=simulate_day(1,slots=1,pickup=6,jobs=jobs,trace=log)
        self.assertEqual([v['start'] for v in log if v['station']=='Shelve'],[3,12])
        self.assertEqual(result['peak_slots'],1)
        self.assertEqual(result['ready_min'],4.5)

    def test_repair_and_no_double_booking(self):
        jobs=[(59,[('Sort',4),('Shelve',1)]) for _ in range(5)]
        log=[]
        simulate_day(1,'flex',outage=30,jobs=jobs,trace=log)
        sorting=[v for v in log if v['station']=='Sort']
        self.assertEqual(sorting[0]['finish'],92)
        self.assertFalse(any(60<=v['start']<90 for v in sorting))
        helper=[v for v in log if v['worker']=='helper']
        self.assertTrue(helper)
        self.assertTrue(all(a['finish']<=b['start'] for a,b in zip(helper,helper[1:])))

    def test_matched_days_and_capacity(self):
        rows=[simulate_day(4555,p,slots=80) for p in POLICIES]
        self.assertEqual(len(set(r['parcels'] for r in rows)),1)
        for r in rows:
            self.assertLessEqual(r['peak_slots'],80)
            self.assertGreater(r['collected_min'],r['ready_min'])
        self.assertEqual(rows[0],simulate_day(4555,slots=80))
