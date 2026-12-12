import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_update(self):
        self.assertAlmostEqual(q_update(2,1,[4,3],False,.1,.5),2.1)
        self.assertAlmostEqual(q_update(2,1,[],True,.1,.5),1.9)
    def test_missing(self):
        with self.assertRaises(ValueError):q_update(2,1,[],False,.1,.5)
