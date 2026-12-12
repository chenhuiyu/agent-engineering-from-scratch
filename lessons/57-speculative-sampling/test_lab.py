import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_target(self):
        p=[.8,.2];q=[.5,.5]
        a,r=correction(p,q)
        self.assertAlmostEqual(sum(a),.7)
        self.assertAlmostEqual(sum(r),.3)
        for x,y,z in zip(a,r,p):
            self.assertAlmostEqual(x+y,z)
    def test_identical(self):
        self.assertEqual(correction([1.,0.],[1.,0.]),([1.,0.],[0,0]))
        with self.assertRaises(ValueError):
            correction([.2],[1.])
