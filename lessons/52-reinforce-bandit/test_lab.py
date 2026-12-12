import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_learning(self):
        self.assertEqual(train(1,0,.1),.5)
        self.assertGreater(train(1,2000,.1,.5),.9)
        self.assertEqual(train(3,100,.1),train(3,100,.1))
    def test_bad_lr(self):
        with self.assertRaises(ValueError):
            train(1,10,0)
