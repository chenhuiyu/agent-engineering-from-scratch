"""Check all 100 bilingual textbooks, including navigation, reference-code equivalence, figures and links."""
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ids = json.loads((ROOT/"editorial/longform-lessons.json").read_text(encoding="utf-8"))
assert ids and len(ids) == len(set(ids))
assert set(ids) == {p.parent.name for p in (ROOT/"lessons").glob("*/test_lab.py")}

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
    if solution not in text:
        # Whitespace, parentheses and line wrapping do not change Python's AST.
        # Require the actual solution's complete top-level statements in order.
        expected=[ast.dump(n,include_attributes=False) for n in ast.parse(solution).body]
        found=False
        for snippet in re.findall(r"^\x60\x60\x60python[ \t]*\n(.*?)^\x60\x60\x60[ \t]*$",text,re.M|re.S):
            try:
                actual=[ast.dump(n,include_attributes=False) for n in ast.parse(snippet).body]
            except SyntaxError:
                continue
            if any(actual[i:i+len(expected)]==expected for i in range(len(actual)-len(expected)+1)):
                found=True
                break
        assert found,(path,"reference code AST differs")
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
errors = []
for lesson in ids:
    en = ROOT/"lessons"/lesson/"TEXTBOOK.md"
    zh = ROOT/"lessons"/lesson/"TEXTBOOK.zh-CN.md"
    assert en.exists() and zh.exists(), lesson
    num=int(lesson.split("-",1)[0])
    try:
        a=inspect(en,False,num)
        b=inspect(zh,True,num)
        assert a==b,(lesson,"locale structure differs")
        verified += 1
    except (AssertionError, FileNotFoundError, SyntaxError) as exc:
        errors.append(str(exc))
        print("CHECK_FAILURE", lesson, exc)
assert not errors, f"{len(errors)} chapters failed textbook validation"
print(f"Verified {verified} migrated tutorials in both languages: sections, reference code, links and figure numbering.")
if pending:
    print(f"Pending: {len(pending)} lesson(s) without TEXTBOOK.md yet: {', '.join(pending)}.")
