import unittest
from projects.runtime import run
from projects.durable import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertEqual(result["answer"],{"extract":7,"validate":1})
        import sqlite3
        db=sqlite3.connect(":memory:")
        p,t,g=build(db)
        self.assertEqual(run(p,t,g,2)["status"],"budget_exhausted")
        p,t,g=build(db)
        resumed=run(p,t,g)
        self.assertEqual([x["args"]["step"] for x in resumed["trace"] if x["tool"]=="execute"],["validate"])
        db.close()

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
