import unittest
from projects.runtime import run
from projects.coding import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertIn("return x + 2",result["answer"])
        p,t,g=build()
        with self.assertRaises(ValueError):
            t["propose"].execute("bad","x + 1","x + 2")

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
