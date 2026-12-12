import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_dependencies(self):
        items={"a":(4,10),"b":(3,1)}
        self.assertEqual(pack(items,{"a":["b"]},6),{"b"})
        self.assertEqual(pack(items,{"a":["b"]},7),{"a","b"})
    def test_missing(self):
        with self.assertRaises(ValueError):pack({"a":(1,1)},{"a":["b"]},1)
