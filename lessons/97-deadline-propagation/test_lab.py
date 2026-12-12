import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(remaining(10,8,5),2)
        self.assertEqual(remaining(10,2,3),3)
        self.assertEqual(remaining(10,11,5),0)
    def test_invalid(self):
        with self.assertRaises(ValueError):remaining(1,0,-1)
