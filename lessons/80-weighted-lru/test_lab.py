import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_eviction(self):
        c=Cache(5);c.put("a",b"aa");c.put("b",b"bbb");c.get("a");c.put("c",b"ccc")
        self.assertIsNone(c.get("b"));self.assertEqual(c.size,5)
        self.assertFalse(c.put("a",b"123456"));self.assertEqual(c.get("a"),b"aa")
    def test_replacement(self):
        c=Cache(3);c.put("a",b"123");c.put("a",b"1");self.assertEqual(c.size,1)
