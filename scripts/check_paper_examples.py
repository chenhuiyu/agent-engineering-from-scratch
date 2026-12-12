"""Execute only explicitly authored Python teaching snippets for P01/P24."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
for paper in ("01","24"):
    for suffix in ("",".zh-CN"):
        path=ROOT/"papers"/f"{paper}{suffix}.md"
        text=path.read_text(encoding="utf-8").split("<!-- editorial-v1:start -->")[0]
        snippets=re.findall(r"^\x60\x60\x60python\n(.*?)^\x60\x60\x60[ \t]*$",text,re.M|re.S)
        assert len(snippets)==2,(path,len(snippets))
        env={}
        for snippet in snippets:
            exec(compile(snippet,str(path),"exec"),env)
        for target in re.findall(r"\]\(([^)\s]+)\)",text):
            if "://" not in target and not target.startswith("#"):
                assert (path.parent/target.split("#",1)[0]).exists(),(path,target)
print("Verified 8 Python snippets across Transformer/PPO bilingual guides and local links.")
