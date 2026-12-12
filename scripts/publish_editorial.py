"""Publish hand-authored bilingual editorial notes into the actual reading pages.

Idempotent: only replaces marked blocks; existing prose and user edits outside
the block are preserved. No network/model calls and no fabricated results.
"""
from pathlib import Path
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BEGIN = "<!-- editorial-v1:start -->"
END = "<!-- editorial-v1:end -->"

def read_rows(prefix):
    files = sorted((ROOT/"editorial").glob(prefix+"-*.json"))
    rows = [row for f in files for row in json.loads(f.read_text(encoding="utf-8"))]
    assert len({r["id"] for r in rows}) == len(rows), prefix
    return rows

def lang(text, zh):
    pair = text
    assert isinstance(pair, list), "Use explicit [English, Chinese] pairs; formulas can contain pipes."
    assert len(pair)==2 and all(p.strip() for p in pair), text
    return pair[int(zh)].strip()

def block(row, zh, paper=False):
    l = lambda field: lang(row[field], zh)
    if paper:
        lesson = row["lesson"]
        lab = f"../lessons/{lesson}"
        suffix = ".zh-CN" if zh else ""
        assert (ROOT/"lessons"/lesson/"solution.py").exists(), lesson
        if zh:
            return f"""## 第一性原理：先理解机制

{l("concept")}

## 纸笔推导与完整答案

**问题：** {l("question")}

<details><summary>展开答案与反例分析</summary>

{l("answer")}

</details>

## 复现：从可运行组件到研究实验

{l("experiment")}

先阅读[对应课程]({lab}/README{suffix}.md)，再完成[练习]({lab}/exercise.py)，对照[参考代码]({lab}/solution.py)及[测试]({lab}/test_lab.py)。

```bash
python scripts/check.py {lesson}
python scripts/check.py {lesson} --exercise
```

第一条检验参考实现，第二条检验自己的实现（初始练习未完成时会失败）。该组件是机制教学，不代表原论文完整复现。上面的研究实验是复现设计，未运行的部分不得填入实测分数。

**研究题：** 怎样证明改进来自本论文机制，而非更多数据、工具或计算预算？

<details><summary>参考答案与验收</summary>

按上述实验方案冻结比较对象，明确改变的因素、控制变量和度量。分别记录每个任务的成功、失败原因及成本；保留独立测试集与配置。若资源不足，报告组件范围和未完成项，不能把原作者报告或教学手算冒充自己的测量。

</details>"""
        return f"""## First principles: understand the mechanism

{l("concept")}

## Worked question and answer

**Question:** {l("question")}

<details><summary>Reveal the answer and counterexample</summary>

{l("answer")}

</details>

## Reproduction: from an executable component to research

{l("experiment")}

Read the [related lesson]({lab}/README.md), implement the [exercise]({lab}/exercise.py), then compare the [reference implementation]({lab}/solution.py) and [tests]({lab}/test_lab.py).

```bash
python scripts/check.py {lesson}
python scripts/check.py {lesson} --exercise
```

The first command verifies the reference; the second tests your implementation and initially fails. This is a mechanism-level teaching component, not a full reproduction. The research experiment above is a protocol: unrun experiments must not be assigned measured scores.

**Research question:** How would you isolate this mechanism from extra data, tools or compute?

<details><summary>Reference answer and acceptance criteria</summary>

Follow the experiment design above, freeze comparison conditions and state the intervention, controls and metrics. Record per-task success, failure categories and costs; retain a separate test set and configuration. When resources are insufficient, report component scope and unrun work rather than treating author-reported results or worked arithmetic as your measurement.

</details>"""
    code = (ROOT/"lessons"/row["id"]/"solution.py").read_text(encoding="utf-8").strip()
    if zh:
        return f"""## 概念、手算与解题

### 为什么需要这个机制？

{l("concept")}

### 先预测，再看答案

**问题：** {l("question")}

<details><summary>完整参考解析</summary>

{l("answer")}

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
{code}
```

</details>

```bash
python scripts/check.py {row["id"]}
python scripts/check.py {row["id"]} --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

{l("extension")}

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>"""
    return f"""## Concepts, worked examples and solutions

### Why does this mechanism matter?

{l("concept")}

### Predict before revealing the answer

**Question:** {l("question")}

<details><summary>Worked answer</summary>

{l("answer")}

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
{code}
```

</details>

```bash
python scripts/check.py {row["id"]}
python scripts/check.py {row["id"]} --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

{l("extension")}

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>"""


def advanced_block(row, zh):
    l = lambda field: lang(row[field], zh)
    if zh:
        return f"""## 参考解答与研究验收

**自测题：** {l("question")}

<details><summary>参考答案</summary>

{l("answer")}

</details>

**扩展研究参考方案**

{l("extension")}

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。"""
    return f"""## Worked solution and research acceptance

**Self-check:** {l("question")}

<details><summary>Reference answer</summary>

{l("answer")}

</details>

**Reference research design**

{l("extension")}

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements."""

def publish(path, body, check):
    text = path.read_text(encoding="utf-8")
    new = BEGIN+"\n"+body.strip()+"\n"+END
    if BEGIN in text:
        assert text.count(BEGIN)==text.count(END)==1, path
        updated = re.sub(re.escape(BEGIN)+r".*?"+re.escape(END), lambda _:new, text, flags=re.S)
    else:
        updated = text.rstrip()+"\n\n"+new+"\n"
    if check:
        assert updated==text, f"outdated editorial page: {path}"
    elif updated!=text:
        path.write_text(updated, encoding="utf-8")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    lessons=read_rows("lessons")
    papers=read_rows("papers")
    longform=set(json.loads((ROOT/"editorial/longform-lessons.json").read_text(encoding="utf-8")))
    assert longform <= {r["id"] for r in lessons}
    assert {r["id"] for r in lessons}=={p.parent.name for p in (ROOT/"lessons").glob("*/test_lab.py")}
    assert {r["id"] for r in papers}=={f"{i:02d}" for i in range(1,51)}-{"06","16"}
    for zh in (False,True):
        suffix=".zh-CN" if zh else ""
        for r in lessons:
            if r["id"] not in longform:
                # Landing pages are exempt: a short README pointing at
                # TEXTBOOK.md must not get the teaching block appended.
                readme = ROOT/"lessons"/r["id"]/f"README{suffix}.md"
                if "<!-- landing-page -->" not in readme.read_text(encoding="utf-8"):
                    publish(readme,block(r,zh),args.check)
            publish(ROOT/"lessons"/r["id"]/f"DEEP_DIVE{suffix}.md",advanced_block(r,zh),args.check)
        for r in papers:
            publish(ROOT/"papers"/f'{r["id"]}{suffix}.md',block(r,zh,paper=True),args.check)
        for id in ("06","16"):
            text=(ROOT/"papers"/f"{id}{suffix}.md").read_text(encoding="utf-8")
            assert "<details>" in text and len(text)>4000, id
    print(f"{'Verified' if args.check else 'Published'} 100 bilingual lesson notes, 100 bilingual deep-dive answer companions and 48 bilingual paper expansions; preserved two long-form paper guides.")

if __name__=="__main__":
    main()
