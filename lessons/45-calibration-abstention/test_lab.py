import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_metrics(self):
        rows=[(.9,True),(.8,False),(.6,True),(.2,False)]
        b,c,r=metrics(rows,.8)
        self.assertAlmostEqual(b,.2125)
        self.assertEqual((c,r),(.5,.5))
        self.assertEqual(metrics(rows,.95)[1:],(0,None))
        self.assertEqual(metrics([(1.,True),(0.,False)],0),(0,1,.5))

    def test_invalid(self):
        for rows,t in [([],0),([(1.2,True)],.5),([(.5,True)],2),([(.5,1)],.5)]:
            with self.assertRaises(ValueError):
                metrics(rows,t)
