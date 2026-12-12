"""Synthetic tenant-scoped evidence retrieval, with explicit abstention."""
import importlib.util
from pathlib import Path

def load_lab(directory):
    path=Path(__file__).resolve().parents[1]/'lessons'/directory/'solution.py'
    spec=importlib.util.spec_from_file_location(directory,path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

bm25=load_lab('22-bm25')
grounding=load_lab('37-grounding')

def answer(actor, question, documents, k=2):
    if not isinstance(actor,str) or not actor or k<1: raise ValueError('invalid request')
    visible={d['id']:d['text'] for d in documents if d.get('owner')==actor or d.get('public') is True}
    tokens=set(question.lower().split())
    matching={i:t for i,t in visible.items() if tokens.intersection(t.lower().split())}
    if not matching: return {'status':'abstain','evidence':[]}
    chosen=bm25.rank(question,matching,k)
    evidence=[(i,matching[i]) for i in chosen]
    assert grounding.verify(evidence,visible)
    return {'status':'evidence','evidence':evidence}

DOCS=[{'id':'public','public':True,'text':'shipping takes five days'}, {'id':'a-policy','owner':'a','text':'refund period thirty days'}, {'id':'b-policy','owner':'b','text':'refund period ten days'}]
if __name__=='__main__': print(answer('a','refund period',DOCS))
