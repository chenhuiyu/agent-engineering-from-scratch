"""Structural checks for individually migrated bilingual long-form tutorials."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ids = json.loads((ROOT/"editorial/longform-lessons.json").read_text(encoding="utf-8"))
assert ids and len(ids) == len(set(ids))
assert set(ids) <= {p.parent.name for p in (ROOT/"lessons").glob("*/test_lab.py")}

def inspect(path, zh, chapter):
    text = path.read_text(encoding="utf-8")
    assert len(text) >= (6000 if zh else 9000), (path, "too short")
    assert "<!-- editorial-v1:" not in text, (path, "duplicate editorial appendix")
    # Strip fenced code blocks before counting headings: a "# ..." comment
    # line inside a python block (e.g. "# {'role': 'system'}") is not a heading.
    nofence = re.sub(r"^\x60\x60\x60[^\n]*\n.*?^\x60\x60\x60[ \t]*$","",text,flags=re.M|re.S)
    assert len(re.findall(r"^# ",nofence,re.M))==1,path
    sections = re.findall(r"^## (\d+)\.",text,re.M)
    assert len(sections)>=7 and sections==[str(i) for i in range(1,len(sections)+1)],path
    anchors=set(re.findall(r'<a name="([^"]+)"></a>',text))
    nav=set(re.findall(r"\]\(#([^\)]+)\)",text))
    assert len(nav)>=5 and nav<=anchors,(path,"navigation")
    assert text.count("<details>")==text.count("</details>")>=4,(path,"worked answers")
    assert len(re.findall(r"^- \[ \]",text,re.M))>=4,(path,"mastery checklist")
    assert "[solution.py](solution.py)" in text and "(exercise.py)" in text,path
    assert "--exercise" in text,path
    # The actual reference must appear, not a different hypothetical solution.
    solution=(path.parent/"solution.py").read_text(encoding="utf-8").strip()
    assert solution in text,(path,"reference code differs")
    figure_pattern=r"^!\[[^\]]+\]\(([^\n]+?\.svg)\)\n\n\*\*"+("图" if zh else "Figure")+r" (\d+\.\d+)\.\*\*"
    figs=re.findall(figure_pattern,text,re.M)
    assert len(figs)>=3 and len({p for p,_ in figs})==len(figs),path
    assert [n for _,n in figs]==[f"{chapter}.{i}" for i in range(1,len(figs)+1)],path
    for target,_ in figs:
        assert target.endswith(".zh-CN.svg")==zh,(path,target,"locale")
    for target in re.findall(r"\]\(([^)\s]+)\)",text):
        if "://" not in target and not target.startswith("#"):
            assert (path.parent/target.split("#",1)[0]).exists(),(path,target)
    # Exclude fenced code, tables, navigation, list items and standalone metadata.
    # This measures prose paragraph size, not line length or visual layout.
    prose=re.sub(r"^\x60\x60\x60[^\n]*\n.*?^\x60\x60\x60[ \t]*$","",text,flags=re.M|re.S)
    prose=re.sub(r"^\|.*$","",prose,flags=re.M)
    prose=re.sub(r"^.*(?:<a name=|</?details>|<summary>|^#+ |^[-*] |^\d+\. |^> |!\[|\]\().*$","",prose,flags=re.M)
    paragraphs=[p.strip() for p in re.split(r"\n\s*\n",prose) if p.strip()]
    maxsize=max((len(p) if zh else len(p.split()) for p in paragraphs),default=0)
    assert maxsize<=(220 if zh else 100),(path,"prose wall",maxsize)
    return len(figs),len(sections)

verified = 0
for lesson in ids:
    # Landing pages are exempt: a short README pointing at TEXTBOOK.md is not
    # a long-form tutorial, so the structure checks below do not apply to it.
    # The marker must be the first line of the lesson's README.md.
    if "<!-- landing-page -->" in (ROOT/"lessons"/lesson/"README.md").read_text(encoding="utf-8"):
        continue
    num=int(lesson.split("-",1)[0])
    a=inspect(ROOT/"lessons"/lesson/"README.md",False,num)
    b=inspect(ROOT/"lessons"/lesson/"README.zh-CN.md",True,num)
    assert a==b,(lesson,"locale structure differs")
    verified += 1
print(f"Verified {verified} migrated tutorials in both languages: anchors, prose, reference code, links, figures and answers.")
