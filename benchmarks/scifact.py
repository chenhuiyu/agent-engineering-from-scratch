"""BEIR SciFact test split: lexical retrieval baselines and fixed ablations.
No model API, external credentials, or redistributed data. Download is opt-in.
"""
import argparse
from collections import Counter,defaultdict
import csv,hashlib,io,json,math,platform,random,re,statistics,subprocess,time
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL="https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip"
MD5="5f7d1de60b170fc8027bb7898e2efca1"
TOKEN=re.compile(r"[^\W_]+",re.UNICODE)

def tokens(text):
    return TOKEN.findall(text.casefold())

def download(path):
    path=Path(path)
    if path.exists():
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with urlopen(URL,timeout=90) as r:
        data=r.read(50_000_001)
    if len(data)>50_000_000 or hashlib.md5(data).hexdigest()!=MD5:
        raise ValueError("unexpected SciFact archive")
    temp=path.with_suffix(".tmp")
    temp.write_bytes(data)
    temp.replace(path)

def load(path):
    raw=Path(path).read_bytes()
    if hashlib.md5(raw).hexdigest()!=MD5:
        raise ValueError("archive checksum differs from upstream BEIR release")
    with ZipFile(io.BytesIO(raw)) as z:
        def member(suffix):
            names=[n for n in z.namelist() if n==suffix or n.endswith("/"+suffix)]
            if len(names)!=1:raise ValueError("missing or ambiguous archive member: "+suffix)
            return z.open(names[0])
        with member("corpus.jsonl") as f:
            corpus={d["_id"]:(d.get("title",""),d["text"]) for d in map(json.loads,f)}
        with member("queries.jsonl") as f:
            queries={d["_id"]:d["text"] for d in map(json.loads,f)}
        with member("qrels/test.tsv") as raw_tsv:
            rows=csv.DictReader(io.TextIOWrapper(raw_tsv,encoding="utf-8"),delimiter="\t")
            qrels=defaultdict(dict)
            for r in rows:
                qrels[r["query-id"]][r["corpus-id"]]=int(r["score"])
    if not qrels or any(q not in queries or any(d not in corpus for d in rel) for q,rel in qrels.items()):
        raise ValueError("invalid qrels")
    return corpus,queries,dict(qrels),hashlib.sha256(raw).hexdigest()

class Index:
    def __init__(self,corpus,include_title=True):
        if not corpus:raise ValueError("empty corpus")
        self.ids=sorted(corpus)
        self.length={}
        self.postings=defaultdict(dict)
        for key in self.ids:
            title,text=corpus[key]
            tf=Counter(tokens((title+" " if include_title else "")+text))
            self.length[key]=sum(tf.values())
            for term,n in tf.items():
                self.postings[term][key]=n
        self.avg=max(1.,statistics.mean(self.length.values()))

    def rank(self,query,mode="bm25",b=.75,k=10,k1=1.2):
        if mode not in {"bm25","overlap"} or not 0<=b<=1 or k<1 or k1<=0:
            raise ValueError("invalid ranking parameters")
        scores=defaultdict(float)
        n=len(self.ids)
        for term in set(tokens(query)):
            postings=self.postings.get(term,{})
            idf=math.log1p((n-len(postings)+.5)/(len(postings)+.5))
            for doc,tf in postings.items():
                if mode=="overlap":
                    scores[doc]+=1
                else:
                    norm=k1*(1-b+b*self.length[doc]/self.avg)
                    scores[doc]+=idf*tf*(k1+1)/(tf+norm)
        ranked=sorted(scores,key=lambda d:(-scores[d],d))[:k]
        if len(ranked)<k:
            ranked.extend(d for d in self.ids if d not in scores)
        return ranked[:k]

def metrics(ranked,relevant,k=10):
    """BEIR-style linear graded gain and positive-relevance recall."""
    if k<1 or len(set(ranked))!=len(ranked):
        raise ValueError("invalid ranking")
    positive={d:v for d,v in relevant.items() if v>0}
    if not positive:raise ValueError("no positive qrels")
    dcg=sum(positive.get(d,0)/math.log2(i+2) for i,d in enumerate(ranked[:k]))
    ideal=sum(v/math.log2(i+2) for i,v in enumerate(sorted(positive.values(),reverse=True)[:k]))
    hits=sum(d in positive for d in ranked[:k])
    rr=next((1/(i+1) for i,d in enumerate(ranked[:k]) if d in positive),0.)
    return {"ndcg@10":dcg/ideal,"recall@10":hits/len(positive),"mrr@10":rr}

def paired_ci(a,b,seed=42,draws=2000):
    delta=[y-x for x,y in zip(a,b)]
    if not delta or len(a)!=len(b):raise ValueError("unpaired samples")
    rng=random.Random(seed)
    n=len(delta)
    estimates=sorted(statistics.mean(rng.choices(delta,k=n)) for _ in range(draws))
    return {"mean_delta":statistics.mean(delta),"percentile_95":[estimates[int(.025*draws)],estimates[min(draws-1,int(.975*draws))]]}

def evaluate(corpus,queries,qrels):
    idx={v:Index(corpus,v) for v in (True,False)}
    variants=[("overlap","overlap",.75,True),("bm25","bm25",.75,True),
              ("no_length_norm","bm25",0.,True),("no_title","bm25",.75,False)]
    outcomes={}
    for name,mode,b,title in variants:
        start=time.perf_counter()
        per={}
        for q in sorted(qrels):
            if not any(v>0 for v in qrels[q].values()):
                continue
            ranked=idx[title].rank(queries[q],mode,b)
            per[q]={"ranking":ranked,**metrics(ranked,qrels[q])}
        if not per:raise ValueError("no evaluable queries")
        avg={key:statistics.mean(x[key] for x in per.values()) for key in ("ndcg@10","recall@10","mrr@10")}
        outcomes[name]={"mean":avg,"elapsed_seconds":time.perf_counter()-start,"per_query":per,"config":{"mode":mode,"b":b,"title":title,"k":10,"k1":1.2}}
    baseline=outcomes["bm25"]["per_query"]
    for name,result in outcomes.items():
        if name!="bm25":
            result["paired_ndcg_delta_vs_bm25"]=paired_ci([baseline[q]["ndcg@10"] for q in sorted(baseline)],[result["per_query"][q]["ndcg@10"] for q in sorted(baseline)])
    return outcomes

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--archive",default="benchmarks/data/scifact.zip")
    p.add_argument("--download",action="store_true")
    p.add_argument("--output",default="benchmarks/results/scifact.json")
    a=p.parse_args()
    if a.download:download(a.archive)
    corpus,queries,qrels,sha=load(a.archive)
    try:
        revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    except (OSError,subprocess.SubprocessError):
        revision=None
    report={"dataset":"BEIR SciFact","split":"test","source":URL,"archive_sha256":sha,
            "upstream_md5":MD5,"git_revision":revision,"python":platform.python_version(),
            "corpus_count":len(corpus),"qrels_query_count":len(qrels),"evaluated_queries":sum(any(v>0 for v in rel.values()) for rel in qrels.values()),"tokenizer":"Unicode word, casefold, no stopwords/stemming","bootstrap_seed":42,
            "variants":evaluate(corpus,queries,qrels)}
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({k:v["mean"] for k,v in report["variants"].items()},indent=2))
    print("Output:",out)

if __name__=="__main__":main()
