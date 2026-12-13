"""Publish individually authored bilingual paper tutorials; preserve editorial notes."""
from pathlib import Path
import argparse
import json
import re
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
BEGIN="<!-- paper-longform-v1:start -->"
END="<!-- paper-longform-v1:end -->"
OLD="<!-- editorial-v1:start -->"
EXISTING={"01","06","16","24"}
NS="{http://www.w3.org/2000/svg}"

def rows(pattern):
    data=[r for p in sorted((ROOT/"editorial").glob(pattern)) for r in json.loads(p.read_text(encoding="utf-8"))]
    assert len(data)==len({r["id"] for r in data}),pattern
    return {r["id"]:r for r in data}

def bilingual(r,k,zh):
    p=r[k]
    if isinstance(p,str):p=p.split("|")
    assert len(p)==2 and all(x.strip() for x in p),(r["id"],k)
    return p[int(zh)].strip()

def paragraph(s,zh):
    # Keep mathematical expressions intact. Split long ordinary prose only.
    if "$" in s or "\x60" in s:return s
    parts=re.split(r"(?<=。)(?=[^。])" if zh else r"(?<=[.!?])\s+(?=[A-Z])",s)
    out=[];buf=""
    for x in parts:
        if not x:continue
        buf+=("" if zh or not buf else " ")+x
        if len(buf)>=(145 if zh else 270):
            out.append(buf.strip());buf=""
    if buf.strip():out.append(buf.strip())
    return "\n\n".join(out)

def figure(id,zh,num):
    filename=id+(".zh-CN" if zh else "")+".svg"
    root=ET.parse(ROOT/"docs/diagrams/textbook"/filename).getroot()
    title=" ".join(root.find(NS+"title").text.split()).replace("[","(").replace("]",")")
    assert title
    cap=("关联课程教学图："+title+"。用于理解相关机制，不是原论文实验图。" if zh else "Companion teaching figure: "+title+". Not an original-paper experimental result.")
    return f"![{title}](../docs/diagrams/textbook/{filename})\n\n**{'图' if zh else 'Figure'} P{num}.** {cap}"

def details(label,body):
    return f"<details>\n<summary>{label}</summary>\n\n{body.strip()}\n\n</details>"

def codeblock(code,lang="python"):
    return "\x60\x60\x60"+lang+"\n"+code.strip()+"\n\x60\x60\x60"

def body(r,old,zh,manifest):
    id=r["id"];lesson=old["lesson"];suffix=".zh-CN" if zh else ""
    figs=[x for x in manifest[lesson] if not x.endswith("-mobile-example")][:3]
    assert len(figs)==3,(id,lesson,figs)
    get=lambda k:paragraph(bilingual(r,k,zh),zh)
    oldget=lambda k:paragraph(bilingual(old,k,zh),zh)
    snippet=r["code"].replace("; ","\n")
    if id=="27":
        snippet="a = 0\nout = []\nfor d in [3, 2, 1]:\n    a = d + .45*a\n    out.append(a)\nassert abs(out[-1]-2.5075)<1e-12"
    lab=(ROOT/"lessons"/lesson/"solution.py").read_text(encoding="utf-8").strip()
    target=f"../lessons/{lesson}"
    chapter=f"{target}/TEXTBOOK{suffix}.md"
    pic=lambda n:figure(figs[n-1],zh,f"{int(id)}.{n}")
    titles=(["研究问题：为什么需要这篇论文？","核心机制：从输入到输出","数学模型与计算直觉","纸笔例题与完整推导","动手实现：验证最小机制","怎样读实验与消融","失败模式与技术取舍","习题、答案与研究验收"] if zh else
            ["Motivation: what problem does the paper solve?","Mechanism: from input to output","Mathematical model and computational intuition","Worked example and derivation","Implementation: verify a minimal mechanism","Reading experiments and ablations","Failure modes and engineering trade-offs","Exercises, answers and research acceptance"])
    nav="\n".join(f"- [{i}. {title}](#paper-section-{i})" for i,title in enumerate(titles,1))
    sec=lambda n,txt:f'<a name="paper-section-{n}"></a>\n\n## {n}. {titles[n-1]}\n\n{txt}'
    commands=codeblock("python scripts/check.py "+lesson+"\npython scripts/check.py "+lesson+" --exercise","bash")
    if zh:
        intro=f"""**学习路线：** 零基础先读第 1–5 节，结合[关联长篇课程]({chapter})补齐概念；熟悉本领域可以直接看公式、失败模式与消融。

> **复现状态：** 本文包含可运行教学数值检查及关联组件实验。原论文完整训练、在线服务或官方 Benchmark 复现没有因此完成。示意数字均不是作者报告或本地性能实测。

### 阅读地图

{nav}"""
        sections=[
          sec(1,get("motivation")),
          sec(2,get("mechanism")+"\n\n"+pic(1)+"\n\n### 原论文贡献与工程实现的区别\n\n"+oldget("concept")),
          sec(3,get("math")+"\n\n"+pic(2)),
          sec(4,"**问题：** "+oldget("question")+"\n\n"+details("展开手算、推导与反例",oldget("answer"))),
          sec(5,"### 5.1 最小可运行检查\n\n以下代码只检验本页的教学算术或逻辑，不能证明原论文模型性能。使用 Python 3.11+ 即可运行。\n\n"+codeblock(snippet)+
              f"\n\n### 5.2 从教学检查到完整组件\n\n[关联教材]({chapter}) · [练习]({target}/exercise.py) · [实际参考实现]({target}/solution.py) · [单元测试]({target}/test_lab.py)\n\n"+
              details("展开关联课程完整参考代码（不是论文完整复现）",codeblock(lab))+"\n\n"+commands+"\n\n第一条运行仓库参考实现的测试，第二条用于完成练习后的验证。"),
          sec(6,oldget("experiment")+"\n\n### 6.1 复现记录怎么写\n\n| 实验要素 | 应保留的证据 |\n|---|---|\n| 比较条件 | 基线和变体的模型/代码版本、输入、预算 |\n| 结果 | 逐题或逐次结果、指标定义、失败分类 |\n| 不确定性 | 种子、重复次数及适用的区间或方差 |\n| 原文对照 | 原论文报告值、差异来源、尚未运行部分 |\n\n先做小组件的正确性检查，再逐步扩大到原论文的任务和资源设置。切勿将上述手算值记为实测。"),
          sec(7,get("limits")+"\n\n"+pic(3)),
          sec(8,"### Q1 · 基础与计算\n\n"+get("question")+"\n\n"+details("展开完整参考答案",get("answer"))+
              "\n\n### Q2 · 编程与反例\n\n完成第 5 节的关联练习，再独立修改一个输入以构造失败例。写出预期结果、边界条件和断言。\n\n"+
              details("展开参考解题路线与代码","第 4 节是本论文机制的参考推导，第 5 节给出了实际关联组件的完整代码。先执行原始测试，再根据第 7 节指出的失败机制构造反例，记录与正常案例的差异。具体实验由第 6 节定义；若机制不在关联组件中，不得将它的测试通过当作论文机制已复现。")+
              "\n\n### Q3 · 专家：复现与消融\n\n如何用第 6 节的方案证明论文机制的贡献，而不是更多数据、调用或计算量？\n\n"+details("展开参考实验设计",oldget("experiment")+"\n\n预先固定评价规则、控制资源、记录逐项结果；若原论文环境不可用，明确报告仅完成教学或组件验证。")+
              f"\n\n**继续学习：** [完整关联课程]({chapter}) · [进阶研读]({target}/DEEP_DIVE{suffix}.md) · [论文目录](README{suffix}.md)")
        ]
    else:
        intro=f"""**Reading route:** If new to the topic, read Sections 1–5 and use the [companion full textbook]({chapter}) for prerequisites. Experienced readers can jump to the mathematics, failure analysis and ablations.

> **Replication status:** This guide contains executable teaching checks and a linked component lab. It does not establish full original training, production-serving or official benchmark replication. Illustrative numbers are not reported paper measurements or local performance results.

### Reading map

{nav}"""
        sections=[
          sec(1,get("motivation")),
          sec(2,get("mechanism")+"\n\n"+pic(1)+"\n\n### Contribution versus implementation\n\n"+oldget("concept")),
          sec(3,get("math")+"\n\n"+pic(2)),
          sec(4,"**Question:** "+oldget("question")+"\n\n"+details("Reveal the calculation, derivation and counterexample",oldget("answer"))),
          sec(5,"### 5.1 Minimal executable check\n\nThis snippet verifies teaching arithmetic or logic only, not the original model's performance. Run with Python 3.11+.\n\n"+codeblock(snippet)+
              f"\n\n### 5.2 From a teaching check to the component\n\n[Companion textbook]({chapter}) · [Exercise]({target}/exercise.py) · [Actual reference implementation]({target}/solution.py) · [Unit tests]({target}/test_lab.py)\n\n"+
              details("Reveal the complete companion lab reference (not a full-paper replication)",codeblock(lab))+"\n\n"+commands+"\n\nThe first runs the reference tests; the second checks your implementation after completing the exercise."),
          sec(6,oldget("experiment")+"\n\n### 6.1 What to retain in the experimental record\n\n| Item | Evidence |\n|---|---|\n| Conditions | Baseline and variant revisions, inputs, budgets |\n| Outcomes | Per-task/trial results, metric definitions, failure categories |\n| Uncertainty | Seeds, repeats, appropriate intervals or variance |\n| Paper comparison | Author-reported values, sources of discrepancies, unrun work |\n\nStart with component correctness before scaling toward the original tasks and resources. Never enter the worked arithmetic as measured performance."),
          sec(7,get("limits")+"\n\n"+pic(3)),
          sec(8,"### Q1 · Foundations and calculation\n\n"+get("question")+"\n\n"+details("Reveal complete worked answer",get("answer"))+
              "\n\n### Q2 · Coding and counterexample\n\nComplete the companion exercise in Section 5. Change one input independently to create a failure case; specify expected behavior, boundary conditions and assertions.\n\n"+
              details("Reveal the reference route and implementation","Section 4 provides the reference mechanism derivation and Section 5 includes the complete actual companion lab code. Run the original tests, then construct a counterexample based on the failure mode in Section 7 and compare with a normal case. Section 6 defines the experiment; if the mechanism is outside the lab scope, do not interpret its passing tests as reproduction of the paper.")+
              "\n\n### Q3 · Expert: reproduction and ablation\n\nHow would the Section 6 protocol isolate the contribution from more data, calls or compute?\n\n"+details("Reveal the reference research design",oldget("experiment")+"\n\nPredeclare the evaluator, control resources and record per-item outcomes. If the original environment is unavailable, report the teaching or component scope only.")+
              f"\n\n**Continue:** [Full companion textbook]({chapter}) · [Deep dive]({target}/DEEP_DIVE{suffix}.md) · [Paper index](README{suffix}.md)")
        ]
    return intro+"\n\n---\n\n"+"\n\n".join(sections)

def validate(path,text,zh,generated):
    assert text.startswith("# "),path
    assert text.count("<details")==text.count("</details>"),path
    if generated:
        assert text.count(BEGIN)==text.count(END)==1,path
        section=text.split(BEGIN,1)[1].split(END,1)[0]
        assert len(re.findall(r"^## \d+\.",section,re.M))==8,path
        assert len(re.findall(r'^<a name="paper-section-\d+"></a>$',section,re.M))==8,path
        pics=re.findall(r"!\[[^\]]+\]\(([^)]+\.svg)\)",section)
        assert len(set(pics))==len(pics)==3,path
        assert all(x.endswith(".zh-CN.svg")==zh for x in pics),path
        assert len(re.findall(r"^### Q\d",section,re.M))==3,path
        assert len(section)>=(2800 if zh else 4300),(path,len(section))
        snippet=re.search(r"^\x60\x60\x60python\n(.*?)^\x60\x60\x60$",section,re.M|re.S)
        assert snippet,path
        exec(compile(snippet[1],str(path),"exec"),{})
        for target in re.findall(r"\]\(([^)\s]+)\)",section):
            if "://" not in target and not target.startswith("#"):
                assert (path.parent/target.split("#",1)[0]).exists(),(path,target)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    authored=rows("paper-longform-*.json")
    old=rows("papers-*.json")
    expected={f"{i:02d}" for i in range(1,51)}
    assert set(authored)==expected-EXISTING
    manifest=json.loads((ROOT/"docs/diagrams/textbook/manifest.json").read_text(encoding="utf-8"))
    sizes={False:[],True:[]}
    for id in sorted(expected):
        for zh in (False,True):
            path=ROOT/"papers"/(id+(".zh-CN" if zh else "")+".md")
            original=path.read_text(encoding="utf-8")
            if id in EXISTING:
                validate(path,original,zh,False)
                continue
            r=authored[id]
            block=BEGIN+"\n"+body(r,old[id],zh,manifest)+"\n"+END
            if BEGIN in original:
                updated=re.sub(re.escape(BEGIN)+r".*?"+re.escape(END),lambda _:block,original,flags=re.S)
            else:
                assert OLD in original,path
                head=original.split("\n## ",1)[0].rstrip()
                updated=head+"\n\n"+block+"\n\n---\n\n"+original[original.index(OLD):]
            assert original.split(OLD,1)[1]==updated.split(OLD,1)[1],path
            validate(path,updated,zh,True)
            sizes[zh].append(len(updated))
            if args.check:
                assert original==updated,(path,"regenerate paper")
            elif original!=updated:
                path.write_text(updated,encoding="utf-8")
    print("Verified 50 bilingual guides: 46 newly expanded pairs, 92 executable teaching checks, 276 localized companion-figure placements.")
    for zh,values in sizes.items():
        print("zh" if zh else "en","min/median/max characters",min(values),sorted(values)[len(values)//2],max(values))

if __name__=="__main__":
    main()
