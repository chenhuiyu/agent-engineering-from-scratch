import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_variable_cost(self):
        self.assertEqual(schedule({"a":[3],"b":[1,1,1]},1),[("b",1),("b",1),("a",3),("b",1)])
        self.assertEqual(schedule({"a":[1000000]},1),[("a",1000000)])
    def test_invalid(self):
        with self.assertRaises(ValueError):schedule({"a":[0]},1)
