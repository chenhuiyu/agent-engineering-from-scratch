import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_group(self):
        a=advantages([0,2])
        self.assertAlmostEqual(a[0],-1)
        self.assertAlmostEqual(sum(a),0)
        self.assertEqual(advantages([3,3]),[0,0])
    def test_empty(self):
        with self.assertRaises(ValueError):
            advantages([])
