import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_stability(self):
        import math
        self.assertAlmostEqual(dpo_loss(-2,-4,-3,-5,1),math.log(2))
        self.assertLess(dpo_loss(-1,-1000,-2,-2,1),1e-8)
        self.assertAlmostEqual(dpo_loss(-1001,-1,-2,-2,1),1000)
    def test_beta(self):
        with self.assertRaises(ValueError):
            dpo_loss(-1,-2,-1,-2,0)
