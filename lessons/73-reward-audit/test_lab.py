import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_proxy(self):
        self.assertEqual(audit([(1,True),(1,False)],.9),{"reward":1,"accuracy":.5,"high_reward_failure":.5})
        self.assertIsNone(audit([(0,True)],1)["high_reward_failure"])
    def test_invalid(self):
        with self.assertRaises(ValueError):audit([],1)
