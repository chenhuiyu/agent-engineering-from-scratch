import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_hysteresis(self):
        self.assertEqual(segments([0,1,1,0,1,0,0],2,2),[(1,5)])
        self.assertEqual(segments([1,1,0],2,2),[(0,2)])
        self.assertEqual(segments([1,0,1],2,2),[])
    def test_invalid(self):
        with self.assertRaises(ValueError):segments([],0,1)
