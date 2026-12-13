"""Conservative, idempotent book editing: navigation, glossary, prose and answers.

Preserves every original non-whitespace character except explicitly transformed
Markdown markers. Fenced code, figures, tables and equations are untouched.
No model calls, no truncation, no fabricated content.
"""
from pathlib import Path
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BEGIN = "<!-- book-navigation:start -->"
END = "<!-- book-navigation:end -->"
ANCHOR = re.compile(r'^<a name="chapter-section-\d+"></a>$', re.M)
DEFINITION = re.compile(r"^> \*\*(Definition\s*[—–-]\s*|定义\s*[—–-]+\s*)(.+?)\*\* (.+)$", re.M)
HEADING = re.compile(r"^## (\d+)\. (.+)$", re.M)
QUESTION = re.compile(r"^### Q(\d+)\b.*$", re.M)
QSTART = re.compile(r"^\*\*(?:Question|Problem|Task|问题|题目|任务)[.。:：]?\*\*", re.M)
ANSWER = re.compile(r"^\*\*(?:Work it through|Work through it|Working|Solution|Answer|Reasoning|Derivation|Reference experiment|Reference design|Reference answer|一步步想|一步步算|一步一步|推导过程|解题过程|参考答案|推导|解答|答案|解题|参考实验|参考设计|参考解法|思路|解析|计算过程|逐步推导|逐步计算)[.。:：]?\*\*", re.M)
FENCE = re.compile(r"^ {0,3}(?:\x60{3,}|~{3,}).*$")
PROTECTED = re.compile(r"\x60+[^\x60]+\x60+|\$\$.*?\$\$|(?<!\\)\$(?:\\.|[^$\n])+\$|!?\[[^\]\n]+\]\([^)\n]+\)|\*\*[^*\n]+\*\*|https?://\S+")
FOLDED = "<!-- book-answer -->"

def fenced_mask(lines):
    active = None
    for line in lines:
        m = FENCE.match(line)
        if m:
            delim = m[0].lstrip()[0]
            if active is None:
                active = delim
            elif active == delim:
                active = None
            yield True
        else:
            yield active is not None

def headings(text):
    return [(int(m[1]),m[2]) for line,inside in zip(text.splitlines(),fenced_mask(text.splitlines()))
            if not inside and (m:=HEADING.match(line))]

def navigation(text, zh):
    if BEGIN in text:
        return text
    hs = headings(text)
    assert len(hs) >= 7 and [n for n,_ in hs] == list(range(1,len(hs)+1)), hs
    practice = next((n for n,t in hs if "习题" in t or "练习题" in t or "exercise" in t.lower()), len(hs)-1)
    groups = [(1, min(4,practice-1), "第一遍 · 直觉与实现" if zh else "First pass · intuition and implementation"),
              (5,practice-1,"第二遍 · 原理、数学与工程取舍" if zh else "Second pass · mechanisms, mathematics and trade-offs"),
              (practice,len(hs),"动手与验收" if zh else "Practice and mastery")]
    nav=[BEGIN,"","## 本章导航" if zh else "## Chapter map","",
         ("新手：按第一遍顺序阅读，再做编程练习；已有基础：直接进入第二遍，按需回查概念。"
          if zh else "New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed."),""]
    for lo,hi,title in groups:
        selected=[(n,t) for n,t in hs if lo<=n<=hi]
        if not selected:continue
        nav.extend(["**"+title+"**",""])
        nav.extend(f"- [{n}. {t}](#chapter-section-{n})" for n,t in selected)
        nav.append("")
    nav.extend([END,""])
    out=[]; inserted=False
    lines=text.splitlines(keepends=True)
    for line,inside in zip(lines,fenced_mask(lines)):
        m=HEADING.match(line.rstrip("\n")) if not inside else None
        if m:
            if not inserted:
                out.append("\n".join(nav)+"\n")
                inserted=True
            out.append(f'<a name="chapter-section-{m[1]}"></a>\n\n')
        out.append(line)
    return "".join(out)

def glossary(text):
    lines=text.splitlines(keepends=True)
    out=[]
    for line,inside in zip(lines,fenced_mask(lines)):
        m=DEFINITION.match(line.rstrip("\n")) if not inside else None
        if m:
            out.append("### "+m[2].rstrip(".。")+"\n\n"+m[3]+"\n")
        else:
            out.append(line)
    return "".join(out)

def split_prose_line(line, zh):
    # Split only single ordinary paragraphs, not list/quote/table/HTML/math,
    # labels such as **Question.**, code or any line with hard Markdown breaks.
    raw=line.rstrip("\n")
    if not raw or raw.startswith((" ","\t","#",">","|","-","* ","+ ","<","![","$$","\\[","\\]")) or raw.endswith("  "):
        return line
    if re.match(r"^\d+[.)]\s",raw):
        return line
    measure=(len if zh else lambda s:len(s.split()))
    cap=200 if zh else 90
    if measure(raw)<=cap:
        return line
    protected=[(m.start(),m.end()) for m in PROTECTED.finditer(raw)]
    pattern=r"[。！？][”’」』）】]*" if zh else r"[.!?][\"')\]]*(?=\s+[A-Z])"
    cuts=[]
    for m in re.finditer(pattern,raw):
        pos=m.end()
        if any(a<=m.start()<b or a<pos<b for a,b in protected):
            continue
        if not zh and re.search(r"(?:\b[A-Z]|\b(?:e\.g|i\.e|etc|vs|Dr|Mr|Mrs|Fig|Eq|No))\.$",raw[:pos]):
            continue
        cuts.append(pos)
    parts=[]; start=0
    for pos in cuts:
        if measure(raw[start:pos])>=cap*.55 and measure(raw[pos:])>=cap*.18:
            parts.append(raw[start:pos].strip())
            start=pos
    if not parts:return line
    parts.append(raw[start:].strip())
    result="\n\n".join(parts)
    assert re.sub(r"\s+","",result)==re.sub(r"\s+","",raw)
    return result+("\n" if line.endswith("\n") else "")

def reflow(text,zh):
    lines=text.splitlines(keepends=True)
    mask=list(fenced_mask(lines))
    out=[]; math=False
    for i,line in enumerate(lines):
        s=line.strip()
        if mask[i]:
            out.append(line);continue
        if s in ("$$",r"\[",r"\]"):
            math=not math
            out.append(line);continue
        prev_blank=i==0 or not lines[i-1].strip()
        next_blank=i==len(lines)-1 or not lines[i+1].strip()
        if math or not (prev_blank and next_blank):
            out.append(line);continue
        out.append(split_prose_line(line,zh))
    return "".join(out)

def fold_answers(text,zh):
    # Detect headings only outside fences, then wrap answer content without
    # touching the question, code fences or later sections.
    lines=text.splitlines(keepends=True)
    mask=list(fenced_mask(lines))
    starts=[i for i,line in enumerate(lines) if not mask[i] and QUESTION.match(line)]
    out=[];cursor=0; folded=0
    for i in starts:
        end=next((j for j in range(i+1,len(lines)) if not mask[j] and
                  (QUESTION.match(lines[j]) or HEADING.match(lines[j]) or ANCHOR.match(lines[j].rstrip("\n")))),len(lines))
        body="".join(lines[i:end])
        # A question's first paragraph is always kept outside the answer.
        if FOLDED in body or '<details' in body:
            continue
        a=ANSWER.search(body)
        if a and QSTART.search(body[:a.start()]):
            prefix=body[:a.start()].rstrip()
            answer=body[a.start():].rstrip()
            assert answer and prefix
            if "<details" not in answer:
                out.append("".join(lines[cursor:i]))
                out.append(prefix+"\n\n"+FOLDED+"\n<details>\n<summary>"+("展开完整解析与代码" if zh else "Reveal full solution and code")+"</summary>\n\n"+answer+"\n\n</details>\n\n")
                cursor=end
                folded+=1
    out.append("".join(lines[cursor:]))
    return "".join(out)

def localize_links(text,zh):
    # Only same-chapter links where the Chinese counterpart is guaranteed.
    if not zh:return text
    return text.replace("](README.md)","](README.zh-CN.md)").replace("](DEEP_DIVE.md)","](DEEP_DIVE.zh-CN.md)")

def edit(text,zh):
    if BEGIN in text:
        return fold_answers(text,zh)
    text=localize_links(text,zh)
    return fold_answers(reflow(glossary(navigation(text,zh)),zh),zh)

def semantic_text(text):
    """Strip only formatting inserted by this tool, then compare all content."""
    text=re.sub(re.escape(BEGIN)+r".*?"+re.escape(END),"",text,flags=re.S)
    text=ANCHOR.sub("",text)
    text=re.sub(r"^> \*\*(?:Definition\s*[—–-]\s*|定义\s*[—–-]+\s*)(.+?)\*\* (.+)$",
                lambda m:"### "+m[1].rstrip(".。")+"\n\n"+m[2],text,flags=re.M)
    text=text.replace(FOLDED,"")
    text=re.sub(r"<details>\n<summary>(?:展开完整解析与代码|Reveal full solution and code)</summary>","",text)
    # Only the new wrapper closing tags are extra; existing ones match on both sides.
    text=text.replace("</details>","")
    return re.sub(r"\s+","",text)

def fenced_blocks(text):
    lines=text.splitlines(keepends=True)
    out=[];block=[]
    for line,inside in zip(lines,fenced_mask(lines)):
        if inside:block.append(line)
        elif block:
            out.append("".join(block));block=[]
    if block:out.append("".join(block))
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    ids=sorted(p.parent.name for p in (ROOT/"lessons").glob("*/test_lab.py"))
    assert len(ids)==100
    totals={"pages":0,"folded_answers":0,"questions":0,"glossary_headings":0}
    for lesson in ids:
        for zh in (False,True):
            path=ROOT/"lessons"/lesson/("TEXTBOOK.zh-CN.md" if zh else "TEXTBOOK.md")
            original=path.read_text(encoding="utf-8")
            source=original
            if lesson in {"52-reinforce-bandit","53-beam-search","55-kv-memory","58-continuous-batching"} and not (path.parent/"research.py").exists():
                source=source.replace("[research.py](research.py)","[组件实验](../../benchmarks/components.py)" if zh else "[component benchmark](../../benchmarks/components.py)")
            if lesson in {"64-constrained-decoding","72-rloo"} and not (path.parent/"research.py").exists():
                # No separate executable research module: use the real design guide.
                source=source.replace("run the research experiment in [research.py](research.py)", "follow the research protocol in [the deep dive](DEEP_DIVE.md)")
                source=source.replace("运行 [research.py](research.py) 里的研究实验","按[进阶研读](DEEP_DIVE.zh-CN.md)中的研究方案设计实验")
                source=source.replace("跑 [research.py](research.py) 里的研究实验","按[进阶研读](DEEP_DIVE.zh-CN.md)中的研究方案设计实验")
            updated=edit(source,zh)
            assert semantic_text(localize_links(source,zh))==semantic_text(updated),(path,"content loss")
            assert fenced_blocks(original)==fenced_blocks(updated),(path,"changed code")
            assert headings(original)==headings(updated),(path,"changed chapter headings")
            assert BEGIN in updated and END in updated,path
            assert len(ANCHOR.findall(updated))==len(headings(updated)),path
            assert edit(updated,zh)==updated,path
            qs=len(QUESTION.findall(updated))
            fs=updated.count(FOLDED)
            assert qs>=4 and fs<=qs,(path,qs,fs)
            if fs<qs:
                lines=updated.splitlines()
                positions=[i for i,line in enumerate(lines) if QUESTION.match(line)]
                for i in positions:
                    end=next((j for j in range(i+1,len(lines)) if QUESTION.match(lines[j]) or HEADING.match(lines[j])),len(lines))
                    block="\n".join(lines[i:end])
                    if FOLDED not in block:
                        labels=re.findall(r"^\*\*[^*\n]+\*\*",block,re.M)
                        print("UNFOLDED",lesson,"zh" if zh else "en",lines[i],labels[:8])
            totals["pages"]+=1;totals["questions"]+=qs;totals["folded_answers"]+=fs
            totals["glossary_headings"]+=len(re.findall(r"^### (?!Q\d\b).+",updated,re.M))
            if args.check:
                assert updated==original,(path,"run edit_textbook_layout.py")
            elif updated!=original:
                path.write_text(updated,encoding="utf-8")
    print(json.dumps(totals,ensure_ascii=False))
    # Report exceptions explicitly rather than hiding them behind a successful count.
    assert totals["folded_answers"]==totals["questions"], totals

if __name__=="__main__":
    main()
