"""Structural checks for individually migrated bilingual long-form tutorials.

The long-form tutorial now lives in TEXTBOOK.md (English) and
TEXTBOOK.zh-CN.md (Chinese). The lesson README.md is a short landing page
pointing at the textbook, so this check inspects the textbook files, not
the READMEs. README-specific structure does not apply here: the textbook
has no jump navigation, uses Q&A sections with full solutions instead of
<details> worked answers, and its explanatory paragraphs run longer than
the old tutorial prose limit. Figure completeness and captions are owned
by scripts/check_visuals.py; this check only verifies that any figures
embedded in a textbook are uniquely and sequentially numbered and
locale-matched.
"""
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
    assert "[solution.py](solution.py)" in text and "(exercise.py)" in text,path
    assert "--exercise" in text,path
    # The actual reference must appear, not a different hypothetical solution.
    solution=(path.parent/"solution.py").read_text(encoding="utf-8").strip()
    assert solution in text,(path,"reference code differs")
    # Figure captions sit on the line right after the image (blank line
    # optional). Chapters whose figures are not embedded yet have none;
    # when figures exist they must be unique, sequentially numbered and
    # locale-matched.
    figure_pattern=r"^!\[[^\]]+\]\(([^\n]+?\.svg)\)\n\n?\*\*"+("图" if zh else "Figure")+r" (\d+\.\d+)\.\*\*"
    figs=re.findall(figure_pattern,text,re.M)
    assert len({p for p,_ in figs})==len(figs),path
    assert [n for _,n in figs]==[f"{chapter}.{i}" for i in range(1,len(figs)+1)],path
    for target,_ in figs:
        assert target.endswith(".zh-CN.svg")==zh,(path,target,"locale")
    for target in re.findall(r"\]\(([^)\s]+)\)",text):
        if "://" not in target and not target.startswith("#"):
            assert (path.parent/target.split("#",1)[0]).exists(),(path,target)
    return len(figs),len(sections)

verified = 0
pending = []
for lesson in ids:
    en = ROOT/"lessons"/lesson/"TEXTBOOK.md"
    zh = ROOT/"lessons"/lesson/"TEXTBOOK.zh-CN.md"
    if not en.exists() or not zh.exists():
        # Textbook not written yet: nothing to validate. The check starts
        # covering a lesson once its TEXTBOOK.md lands.
        pending.append(lesson)
        continue
    num=int(lesson.split("-",1)[0])
    a=inspect(en,False,num)
    b=inspect(zh,True,num)
    assert a==b,(lesson,"locale structure differs")
    verified += 1
print(f"Verified {verified} migrated tutorials in both languages: sections, reference code, links and figure numbering.")
if pending:
    print(f"Pending: {len(pending)} lesson(s) without TEXTBOOK.md yet: {', '.join(pending)}.")
