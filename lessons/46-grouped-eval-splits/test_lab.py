import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_groups_and_stability(self):
        rows=[(str(g),i) for g in range(100) for i in range(3)]
        a,b=split(rows,"seed",.3)
        self.assertTrue(a and b)
        self.assertFalse({g for g,_ in a}&{g for g,_ in b})
        self.assertEqual(len(a)+len(b),len(rows))
        c,d=split(reversed(rows),"seed",.3)
        self.assertEqual(set(a),set(c))
        self.assertEqual(set(b),set(d))
        e,f=split(rows+[("new",1)],"seed",.3)
        self.assertEqual(a,[r for r in e if r[0]!="new"])
        self.assertEqual(b,[r for r in f if r[0]!="new"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            split([("",1)],"s",.5)
        with self.assertRaises(ValueError):
            split([],"s",1)
