import unittest
from projects.runtime import run
from projects.memory import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertEqual(result["answer"],[2,"zh"])
        p,t,g=build()
        with self.assertRaises(ValueError):
            t["update"].execute("language",0,"bad")

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
