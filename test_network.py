import unittest
from app import compare, DEFAULT
from parcel_network import simulate, workload

class NetworkTests(unittest.TestCase):
    def test_merge(self):
        jobs=[(0,[('Identify',1),('Relabel',1),('Sort',1),('Shelve',1)]),
              (0.1,[('Identify',1),('Sort',1),('Shelve',1)])]
        r,log=simulate(jobs)
        self.assertEqual([v['parcel'] for v in log if v['station']=='Sort'],[2,1])
        self.assertAlmostEqual(r['mean_minutes'],3.05)

    def test_ties_capacity_and_drain(self):
        jobs=[(599,[('Shelve',2)]) for i in range(3)]
        r,log=simulate(jobs,shelf_servers=2,shelf_rate=60)
        self.assertEqual([v['wait'] for v in log],[0,0,2])
        self.assertEqual(r['unfinished_at_close'],3)
        self.assertEqual(r['minutes_after_close'],3)
        self.assertEqual(r['Shelve_peak'],1)

    def test_reproducibility(self):
        p=dict(DEFAULT,days=3,sort_a=90)
        self.assertEqual(compare(p),compare(p))
        self.assertEqual(compare(p)['gain'],0)

    def test_routing(self):
        for f in [0,1]:
            for t,route in workload(14,fraction=f):
                self.assertEqual(len(route),3+f)
                self.assertTrue(0<=t<600)

    def test_invalid(self):
        for k,v in [('days',0),('staff_b',1.5),('fraction',1.1),('peak',-1)]:
            with self.assertRaises(ValueError):
                compare(dict(DEFAULT,**{k:v}))
