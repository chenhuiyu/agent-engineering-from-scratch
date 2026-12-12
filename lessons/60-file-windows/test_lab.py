import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_window(self):
        self.assertEqual(window("a\nb\nc\nd",2,4,2),([(2,"b"),(3,"c")],True))
        self.assertEqual(window("a",1,10,2),([(1,"a")],False))
        self.assertEqual(window("a",5,6,1),([],False))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            window("a",0,1,1)
