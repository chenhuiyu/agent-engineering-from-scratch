import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_batches(self):
        self.assertEqual(schedule([1,5,1,1],2,False),[1,5,6,6])
        self.assertEqual(schedule([1,5,1,1],2,True),[1,5,2,3])
        self.assertEqual(schedule([2,3],1,True),[2,5])
    def test_edges(self):
        self.assertEqual(schedule([],2,True),[])
        with self.assertRaises(ValueError):
            schedule([0],2,True)
