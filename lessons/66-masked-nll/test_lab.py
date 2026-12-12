import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_stability(self):
        import math
        self.assertAlmostEqual(nll([[1000,1000],[]],[1,-100],[True,False]),math.log(2))
        self.assertAlmostEqual(nll([[0,0],[0,0]],[0,1],[1,1]),math.log(2))
    def test_empty(self):
        with self.assertRaises(ValueError):nll([[1]],[-100],[False])
