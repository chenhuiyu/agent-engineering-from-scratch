import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_bins(self):
        self.assertAlmostEqual(ece([(.9,True),(.1,False)],2)[0],.1)
        self.assertEqual(ece([(1,True),(0,False)],2)[0],0)
    def test_invalid(self):
        with self.assertRaises(ValueError):ece([],2)
