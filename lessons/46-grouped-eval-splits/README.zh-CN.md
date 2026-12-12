# 评估数据泄漏与分组留出

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../33-paired-evals/README.zh-CN.md)

**L5 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

Agent Benchmark 常包含关联样本：工单改写、对话多轮或同一文档派生任务。逐行随机划分会让近重复样本进入训练和测试两侧，夸大泛化能力。应根据稳定 Group ID 或多种血缘关系的连通分量划分。带种子的哈希实现与输入顺序无关的确定性分配，只保证期望上的分组比例，不保证精确样本比例。部署时间漂移场景应按时间留出后续分组。本实验审计分组重叠，无法识别 Group 标注错误的语义重复。

图：用种子对组 ID 做 SHA-256 哈希，把一组的全部行分到同一侧，且与输入顺序无关。

![按组切分，而不是按行切分](../../docs/diagrams/mermaid/46-grouped-eval-splits-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Rows: (group_id, item)"] --> B["Hash: SHA-256(seed, group_id)"]
    B --> C["Deterministic assignment"]
    C --> D["All rows of a group share one split"]
    D --> E["Train and test, order preserved"]
    E --> F["Balances groups only in expectation"]
    G["Temporal drift"] --> H["Hold out later groups chronologically"]
```
</details>

## 2. 具体案例

工单 A 的三个改写无论如何打乱都进入同一集合。新增无关工单不改变已有分组归属。验证集用于选择 Prompt 和模型，测试集保持独立。

图：工单 A 的三个改写即使打乱也在同一侧；新工单不会移动已有分组。

![工程案例：工单 A 的三个变体待在一起](../../docs/diagrams/mermaid/46-grouped-eval-splits-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Ticket A: 3 paraphrase variants"] --> B["Same group_id"]
    B --> C["All three land in one split, even shuffled"]
    D["New ticket B"] --> E["Hash assigns B independently"]
    E --> F["Existing groups do not move"]
    C --> G["Validation and test stay independent"]
    F --> G
```
</details>

## 3. 动手实验

实现 split(rows, seed, test_fraction)，每项为 (group_id: str, item)。返回 train、test 两个列表，分别保留输入顺序；比例严格在 0 与 1 之间，Group ID 非空；采用 SHA-256 及无歧义的种子/分组序列化。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 46-grouped-eval-splits --exercise
python scripts/check.py 46-grouped-eval-splits
```

## 4. 故障驱动进阶作业

在合成改写数据上比较逐行与分组划分的得分。增加时间留出，报告分组数、类别失衡及按组聚类的置信区间。冻结评估数据清单并记录哈希。

图：近重复样本跨越训练/测试边界会抬高分数；标错的组逃不过人工审计之外的检查。

![随机按行切分会泄漏近重复样本](../../docs/diagrams/mermaid/46-grouped-eval-splits-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Random row split"] --> B["Near-duplicates cross train/test"]
    B --> C["Inflated generalization score"]
    D["Group split"] --> E["No leakage across boundary"]
    F["Mislabeled groups"] --> G["Lab cannot detect semantic links"]
    G --> H["Audit groups, freeze manifest with hash"]
    E --> H
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

随机行拆可泄露关联任务。按用户、文档、仓库或相似连通簇分整组；未来部署可时间留出。去重可漏改写。选模前冻结 Test。

### 先预测，再看答案

**问题：** 三改写同源，两 Train 一 Test，为何分虚高？

<details><summary>完整参考解析</summary>

模型记源特定答案非泛化。三者整组；相似链 A~B~C 连通分量同侧。拆后监控簇大小和任务分布。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def split(rows, seed, test_fraction):
    import hashlib, json, math
    if not isinstance(seed,str) or not math.isfinite(test_fraction) or not 0 < test_fraction < 1:
        raise ValueError("invalid split parameters")
    train,test=[],[]
    for row in rows:
        group,_ = row
        if not isinstance(group,str) or not group:
            raise ValueError("invalid group")
        key=json.dumps([seed,group],ensure_ascii=False,separators=(",",":")).encode()
        bucket=int.from_bytes(hashlib.sha256(key).digest()[:8],"big")/2**64
        (test if bucket < test_fraction else train).append(row)
    return train,test
```

</details>

```bash
python scripts/check.py 46-grouped-eval-splits
python scripts/check.py 46-grouped-eval-splits --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

造重复改写簇，记忆基线比行随机、整簇、时间。验无跨界、冻结 IDs/版本。报组数、类平衡、时间范围和表现。巨型簇使拆不可行则改语料或说明局限。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
