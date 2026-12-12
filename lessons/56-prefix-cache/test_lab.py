import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_namespace(self):
        c=Cache();c.add(("A","v1"),[1,2,3])
        self.assertEqual(c.reused(("A","v1"),[1,2,4]),2)
        self.assertEqual(c.reused(("B","v1"),[1,2,3]),0)
        self.assertEqual(c.reused(("A","v2"),[1,2,3]),0)
    def test_overlap(self):
        c=Cache();c.add("a",[1,2]);c.add("a",[1,2,3,4])
        self.assertEqual(c.reused("a",[1,2,3,5]),3)
