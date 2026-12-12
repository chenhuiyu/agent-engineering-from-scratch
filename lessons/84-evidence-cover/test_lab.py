import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_cover(self):
        docs={"a":(2,{"x","y"}),"b":(1,{"z"}),"c":(2,{"x"})}
        self.assertEqual(cover({"x","y","z"},docs,3),(["a","b"],set()))
        self.assertEqual(cover({"q"},docs,1),([],{"q"}))
    def test_invalid(self):
        with self.assertRaises(ValueError):cover(set(),{"x":(0,set())},1)
