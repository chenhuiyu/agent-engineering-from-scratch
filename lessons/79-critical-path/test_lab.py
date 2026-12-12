import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_parallel(self):
        self.assertEqual(critical_path({"a":2,"b":4,"c":3},{"c":["a","b"]}),{"a":2,"b":4,"c":7})
    def test_cycle(self):
        with self.assertRaises(ValueError):critical_path({"a":1,"b":1},{"a":["b"],"b":["a"]})
