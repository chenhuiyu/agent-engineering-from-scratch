import argparse,importlib,json
from .runtime import run

NAMES=["research","durable","memory","cascade","coding","analytics","calendar","extraction","incident","multimodal"]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("name",choices=NAMES)
    args=parser.parse_args()
    mod=importlib.import_module("projects."+args.name)
    policy,tools,goal=mod.build()
    result=run(policy,tools,goal)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"]=="finished" else 1

if __name__=="__main__":
    raise SystemExit(main())
