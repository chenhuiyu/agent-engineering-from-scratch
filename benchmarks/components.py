"""Measured deterministic teaching experiments, not public-model benchmark results."""
import importlib.util,json,random,statistics,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def lesson(name):
    spec=importlib.util.spec_from_file_location("lab_"+name,ROOT/"lessons"/name/"solution.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
def main():
    bandit=lesson("52-reinforce-bandit")
    schedule=lesson("58-continuous-batching")
    kv=lesson("55-kv-memory")
    beam=lesson("53-beam-search")
    rng=random.Random(42)
    lengths=[rng.randint(1,128) for _ in range(200)]
    report={"scope":"synthetic deterministic component experiments; no model or GPU benchmark",
            "seed":42,"python":platform.python_version(),"request_lengths":lengths}
    report["bandit"]={str(b):{"mean_final_p":statistics.mean(vals),"stdev":statistics.stdev(vals),"per_seed":vals}
                      for b in (0,.5) for vals in [[bandit.train(s,2000,.1,b) for s in range(30)]]}
    report["scheduler"]={str(mode):{"mean_completion_ticks":statistics.mean(vals),"makespan_ticks":max(vals),"per_request":vals}
                          for mode in (False,True) for vals in [schedule.schedule(lengths,8,mode)]}
    report["kv_pages"]={str(block):{"used_bytes":used,"reserved_bytes":reserved,"waste_fraction":(reserved-used)/reserved}
                        for block in (4,16,32,64) for used,reserved in [kv.memory(lengths,32,8,128,2,block)]}
    tree={"S":[("A",4),("B",3)],"A":[("X",0)],"B":[("Y",10)]}
    report["beam"]={str(w):beam.search(tree,"S",w,2) for w in (1,2)}
    out=ROOT/"benchmarks"/"results"/"components.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("bandit","scheduler","kv_pages","beam")},indent=2))
if __name__=="__main__":main()
