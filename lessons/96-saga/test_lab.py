import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_reverse(self):
        events=[]
        def fail():raise ValueError("failure")
        result=saga([("a",lambda:events.append("a"),lambda:events.append("-a")),("b",lambda:events.append("b"),lambda:events.append("-b")),("c",fail,lambda:None)])
        self.assertEqual(result["status"],"compensated");self.assertEqual(events,["a","b","-b","-a"])
    def test_compensation_failure(self):
        def fail():raise ValueError()
        self.assertEqual(saga([("a",lambda:None,fail),("b",fail,lambda:None)])["status"],"reconcile")
