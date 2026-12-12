import unittest
from projects.runtime import run
from projects.analytics import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertAlmostEqual(result["answer"]["value"],10/12)
        p,t,g=build()
        self.assertIsNone(run(p,t,dict(g,segment="empty"))["answer"]["value"])

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
