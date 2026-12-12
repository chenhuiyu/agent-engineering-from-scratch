import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_ttl(self):
        m=Memory();m.put("a","fact",10,5);self.assertEqual(m.get("a",14.9),"fact");self.assertIsNone(m.get("a",15))
        with self.assertRaises(ValueError):m.get("a",14)
    def test_overwrite(self):
        m=Memory();m.put("a","old",1,1);m.put("a","new",2,2);self.assertEqual(m.get("a",3),"new")
