import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_merge(self):
        self.assertEqual(merge_step({("a","b"):3,("a","c"):1}),(("a","b"),{("ab",):3,("a","c"):1}))
        self.assertEqual(merge_step({("a","a","a"):1}),(("a","a"),{("aa","a"):1}))
    def test_stop(self):
        self.assertEqual(merge_step({("a",):1}),(None,{("a",):1}))
