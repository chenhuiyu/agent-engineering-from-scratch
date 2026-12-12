import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_selection(self):
        tests={"t1":(2,{"a","b"}),"t2":(1,{"c"})}
        self.assertEqual(select_tests({"a","b","c"},tests,3),(["t1","t2"],set()))
        self.assertEqual(select_tests({"x"},tests,3),([],{"x"}))
    def test_bad(self):
        with self.assertRaises(ValueError):select_tests(set(),{"t":(0,set())},1)
