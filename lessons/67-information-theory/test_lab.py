import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_values(self):
        import math
        h,k=information([.5,.5],[.5,.5]);self.assertAlmostEqual(h,math.log(2));self.assertEqual(k,0)
        self.assertEqual(information([1,0],[0,1]),(0,math.inf))
    def test_invalid(self):
        with self.assertRaises(ValueError):information([.3],[1])
