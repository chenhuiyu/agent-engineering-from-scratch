# RAG：让模型回答之前先找到证据

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做研究实验。**

## 1. 先理解问题

模型可能生成可信语气的文字却不懂私有手册。RAG 先搜文档，把相关片段作为输入。检索像查手册，生成像根据手册回答，两者可独立失败。

![全证据覆盖比例](../../docs/diagrams/textbook/09-concept.zh-CN.svg)

**图 9.1.** 检索与生成可能独立失败。

## 2. 纸笔预测

问题退货期限多久？A 说30天，B 只说配送。仅返回 B 时即使完美证据约束回答器也须拒答；找到 A 却说60天仍错。用合成标注事实 ID 测检索瓶颈，非实际模型。

![全证据覆盖比例](../../docs/diagrams/textbook/09-worked.zh-CN.svg)

**图 9.2.** 手工别名改写为 refund，并非训练所得向量模型。

## 3. 从零运行

```bash
python lessons/09-rag-retrieval/research.py
```

无需 API Key/GPU。也可 [在 Colab 运行](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb)。完整代码：

```python
import re,statistics
DOCS={"a":("return window 30 days",{"return"}),
      "b":("shipping delivery 5 days",{"shipping"}),
      "c":("refund processed after inspection",{"refund"}),
      "d":("exchange store credit",{"exchange"})}
QUERIES=[("return window",{"a"},{"return"}),
         ("delivery",{"b"},{"shipping"}),
         ("reimbursement status",{"c"},{"refund"}),
         ("return and reimbursement",{"a","c"},{"return","refund"})]
ALIASES={"reimbursement":"refund"}

def words(text,rewrite):
    w=re.findall(r"[a-z]+",text.lower())
    return {ALIASES.get(t,t) if rewrite else t for t in w}

def rank(query,rewrite,k):
    q=words(query,rewrite)
    return sorted(DOCS,key=lambda d:(-len(q&words(DOCS[d][0],False)),d))[:k]

def experiment():
    result={}
    for rewrite in (False,True):
        for k in (1,2):
            rows=[]
            for q,relevant,required in QUERIES:
                found=rank(q,rewrite,k)
                facts=set().union(*(DOCS[d][1] for d in found))
                rows.append({"query":q,"retrieved":found,"recall":len(relevant&set(found))/len(relevant),
                             "all_evidence":required<=facts})
            result[f"rewrite={rewrite},k={k}"]={"mean_recall":statistics.mean(r["recall"] for r in rows),
                   "evidence_coverage":statistics.mean(r["all_evidence"] for r in rows),"rows":rows}
    return result

def verify():
    assert rank("reimbursement status",True,1)==["c"]
    r=experiment()
    assert r["rewrite=True,k=2"]["evidence_coverage"]==1
    assert r["rewrite=False,k=1"]["evidence_coverage"]<1
verify()
print(experiment())
```

![全证据覆盖比例](../../docs/diagrams/textbook/09-quantitative.zh-CN.svg)

**图 9.3.** 四个人工问题，一题需两份来源，因此 k=1 无法全覆盖。

## 4. 逐段解释代码

DOCS 存文本及事实；words 转集合，可选别名改写同义词；rank 计词重合，以 ID 平局；理想检查器比必要事实与检索事实并集。覆盖不是回答准确，别名为玩具手工规则非学习语义检索。

## 5. 深入数学与工程原理

R 为相关集合、C_k 为候选，Recall@k=交集数/相关数；重排仅换 C_k 顺序，不能恢复遗漏。多跳所需 F 全覆盖时理想证据检查器才成功；真实生成可在全证据下仍失败。共享标注测词法/语义检索，再用 Oracle 证据隔离生成器；Test 不选参数。

## 6. 三层练习

**入门：** 先预测结果再运行；解释每个输出字段，并修改一条输入。

**进阶：** 加重复查询词干扰、否定及缺来源问题，分别报召回、全证据及无依据回答率。运行 SciFact 真实 BM25/词重合，再设计留出同义词测试，不在同四题调别名。

**专家：** 提交包含种子、版本、基线、反例、结果和限制的实验报告；列出生产不变量与故障恢复策略。合成实验不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

手工别名改写为 refund，并非训练所得向量模型。 四个人工问题，一题需两份来源，因此 k=1 无法全覆盖。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

重复词不增加集合重合数。否定文档可高分却不支持结论。缺来源样例应拒答。冻结 qrels 留出集比较 BM25/dense/RRF，分报召回与支持。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测

独立解释基础机制，写一个错误实现可触发的失败测试。完成 [原始练习](exercise.py)，对照 [参考实现](solution.py)，再阅读进阶讲义。
