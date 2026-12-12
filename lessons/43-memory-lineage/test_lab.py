import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_derivation(self):
        edges=[("m1","f1"),("m1","s1"),("f1","v1"),("s1","cache"),("v1","cache"),("m2","s2")]
        self.assertEqual(affected(edges,["m1"]),{"m1","f1","s1","v1","cache"})
        self.assertEqual(affected(edges,["m1","m2"]),{"m1","f1","s1","v1","cache","m2","s2"})

    def test_cycle_and_missing(self):
        self.assertEqual(affected([("a","b"),("b","a"),("a","b")],["a"]),{"a","b"})
        self.assertEqual(affected([],["missing"]),{"missing"})
        self.assertEqual(affected([],[]),set())
