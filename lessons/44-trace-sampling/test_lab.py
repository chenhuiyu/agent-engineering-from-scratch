import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_weighting(self):
        self.assertAlmostEqual(estimate_error_rate([(True,1)]*20+[(False,.1)]*98,1000),.02)
        self.assertAlmostEqual(estimate_error_rate([(True,.25),(False,.25)],10),.4)
        self.assertEqual(estimate_error_rate([],10),0)

    def test_invalid(self):
        for sample,n in [([(True,0)],10),([(True,float("nan"))],10),([],0),([(True,1)]*2,1)]:
            with self.assertRaises(ValueError):
                estimate_error_rate(sample,n)
