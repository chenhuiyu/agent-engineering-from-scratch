import unittest
from projects.runtime import run
from projects.extraction import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertEqual(result["answer"]["fields"]["total_cents"],700)
        p,t,g=build()
        self.assertEqual(run(p,t,{"doc":"bad"})["status"],"tool_error")

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
