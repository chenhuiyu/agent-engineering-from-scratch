"""Execute trusted textbook research code and notebook core cells."""
import importlib.util,json,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
IDS=["02-http-pagination","05-tool-calling","06-agent-loop","08-context-engineering","09-rag-retrieval","10-memory","13-harness","33-paired-evals","49-ppo-objective","51-grpo-advantages","54-online-attention","57-speculative-sampling"]
def main():
    report={"scope":"deterministic synthetic teaching experiments, not live model or GPU results",
            "python":platform.python_version(),"experiments":{}}
    for lesson in IDS:
        folder=ROOT/"lessons"/lesson
        spec=importlib.util.spec_from_file_location("research_"+lesson,folder/"research.py")
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        mod.verify()
        result=mod.experiment()
        notebook=json.loads((folder/"research.ipynb").read_text(encoding="utf-8"))
        env={"__name__":"__notebook__"}
        # Optional visualization is not a core dependency.
        for cell in notebook["cells"]:
            if cell["cell_type"]=="code":
                source="".join(cell["source"])
                if "import matplotlib" not in source:
                    exec(compile(source,str(folder/"research.ipynb"),"exec"),env)
        assert env["experiment"]()==result, lesson
        report["experiments"][lesson]=result
    out=ROOT/"benchmarks"/"results"/"textbook.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Verified {len(IDS)} research modules and notebook core cells")
if __name__=="__main__":main()
