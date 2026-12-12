# 分页：为什么下一页不一定是第 2 页

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

假设商城有一百万订单，一次返回全部既慢又占内存。Page 是一小批数据，Cursor 是服务端告诉你的续读凭证。API 就是两个程序之间约定的交互契约。空页也可能带下一页凭证，不能直接停。

![重复记录数](../../docs/diagrams/textbook/02-concept.zh-CN.svg)

**图 2.1.** 游标是服务端续读契约，不是页码。

## 2. 纸笔预测

第一步读前两项 [10,20]。第二步插入 5。第三步 offset=2 重复 20；20 后的 Keyset 避免该重复却漏 5。第四步分别对照原快照与最终集合。下面用列表模拟，不是数据库或真实 HTTP。

![重复记录数](../../docs/diagrams/textbook/02-worked.zh-CN.svg)

**图 2.2.** 读完 [10,20] 后插入 5，偏移位置改变，键集看不到边界前的新记录。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/02-http-pagination/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
def collect(mode, page_size=2):
    original=[10,20,30,40]
    current=original[:]
    out=[]
    cursor=None
    offset=0
    requests=0
    while True:
        source=original if mode=="snapshot" else current
        if mode=="offset":
            page=source[offset:offset+page_size]
        else:
            page=[x for x in source if cursor is None or x>cursor][:page_size]
        requests+=1
        if not page:break
        out.extend(page)
        cursor=page[-1]
        offset+=len(page)
        if requests==1:current.insert(0,5)
    return {"items":out,"duplicates":len(out)-len(set(out)),
            "missing_snapshot":sorted(set(original)-set(out)),
            "missing_final":sorted(set(current)-set(out)),
            "requests":requests}

def experiment():
    return {m:collect(m) for m in ("offset","keyset","snapshot")}

def verify():
    r=experiment()
    assert r["offset"]["duplicates"]==1
    assert r["keyset"]["duplicates"]==0
    assert r["snapshot"]["items"]==[10,20,30,40]
    assert r["keyset"]["missing_final"]==[5]
verify()
print(experiment())
```

![重复记录数](../../docs/diagrams/textbook/02-quantitative.zh-CN.svg)

**图 2.3.** 确定性列表样例的重复数，非数据库耗时。

## 4. 逐段解释代码

collect 保存 original（不变）和 current（可变）；cursor 为已读最后 ID，offset 为返回位置计数；列表推导筛严格更大键；模拟服务无剩余才停止；集合测遗漏重复而非顺序。真实 API 应跟随 next cursor，不能照搬空列表停止。

## 5. 深入数学与工程原理

从排序列表出发，Offset 取位置 o 到 o+k−1；Keyset 取严格大于上次最后键的前 k 项。适当 B-tree 范围读取约 O(log N+k)，大 OFFSET 可能访问 O(o+k) 项。时间戳平局需唯一复合键。两种方案都不会自动冻结数据集；快照隔离或高水位改变契约，游标之前迟到的数据仍需对账。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 改页长 1/3，先预测再跑；第一页后加删除，区分漏原始数据与已删除数据。然后基于基础课实现 opaque cursor 客户端，拒重复游标并限制请求。生产同步设计需写快照契约、重试和增量对账。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

读完 [10,20] 后插入 5，偏移位置改变，键集看不到边界前的新记录。 确定性列表样例的重复数，非数据库耗时。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

页长 1 重复 10，页长 3 重复 30，两种偏移均漏 5。只在有效未见游标上推进；共享 deadline 重试读取，以重叠窗口和 ID 对账迟到数据。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
