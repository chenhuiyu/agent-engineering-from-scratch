import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_chain(self):
        self.assertEqual(impact({"A":{"B"},"B":{"C"},"D":set()},{"C"}),{"A","B","C"})
        self.assertEqual(impact({"A":{"B"},"B":{"A"}},{"A"}),{"A","B"})
    def test_empty(self):
        self.assertEqual(impact({},{"new"}),{"new"})
