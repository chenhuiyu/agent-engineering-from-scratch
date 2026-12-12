import unittest
from projects.runtime import run
from projects.multimodal import build

class ProjectTest(unittest.TestCase):
    def test_end_to_end(self):
        policy,tools,goal=build()
        result=run(policy,tools,goal)
        self.assertEqual(result["status"],"finished")
        self.assertGreaterEqual(len(result["trace"]),2)
        self.assertEqual(result["answer"],{"source":"i1","modality":"image","evidence":"blue bicycle"})
        p,t,g=build()
        self.assertEqual(run(p,t,{"source":"a1"})["answer"]["modality"],"audio")

    def test_budget(self):
        policy,tools,goal=build()
        self.assertEqual(run(policy,tools,goal,1)["status"],"budget_exhausted")
