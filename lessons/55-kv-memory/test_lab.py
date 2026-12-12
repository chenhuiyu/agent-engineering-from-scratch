import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_geometry(self):
        used,res=memory([17,32],32,8,128,2,16)
        self.assertEqual(used,49*131072)
        self.assertEqual(res,64*131072)
        self.assertEqual(memory([0],1,1,1,2,16),(0,0))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            memory([-1],1,1,1,2,16)
