import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_exploration(self):
        self.assertEqual(choose([[1],[]]),1)
        self.assertEqual(choose([[.5]*20,[.5]]),1)
        self.assertEqual(choose([[1],[1]]),0)
    def test_invalid(self):
        with self.assertRaises(ValueError):choose([[2]])
