import unittest
from projects.runtime import run
from projects.calendar import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertEqual(result["answer"],{"event":"Tue 10"})
        p,t,g=build(approval=None)
        self.assertEqual(run(p,t,g)["status"],"tool_error")

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
