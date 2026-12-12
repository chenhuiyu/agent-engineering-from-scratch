import unittest
from knowledge_demo import answer,DOCS
class KnowledgeTest(unittest.TestCase):
    def test_tenant(self):
        self.assertEqual(answer('a','refund period',DOCS)['evidence'],[('a-policy','refund period thirty days')])
    def test_abstain(self):
        self.assertEqual(answer('c','refund period',DOCS)['status'],'abstain')
    def test_public(self):
        self.assertEqual(answer('c','shipping',DOCS)['evidence'],[('public','shipping takes five days')])
    def test_missing_identity(self):
        with self.assertRaises(ValueError): answer('','refund',DOCS)
