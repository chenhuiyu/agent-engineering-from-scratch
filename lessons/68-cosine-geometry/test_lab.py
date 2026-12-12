import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_geometry(self):
        self.assertAlmostEqual(cosine([3,4],[6,8]),1)
        self.assertEqual(cosine([1,0],[0,1]),0)
        self.assertAlmostEqual(cosine([1e300,1e300],[1,1]),1)
    def test_zero(self):
        with self.assertRaises(ValueError):cosine([0],[1])
