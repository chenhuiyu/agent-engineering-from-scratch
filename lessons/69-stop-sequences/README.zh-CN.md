# 流式停止序列检测

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../19-streaming/README.zh-CN.md)

**L1 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

停止序列可能跨越流式 chunk。输出缓冲 token 前保留与停止序列前缀匹配的后缀，否则停止文本可能泄漏。本实验处理一个非空 token 序列，不处理多个重叠停止字符串或字节对齐。

![Streaming stop-sequence detection](../../docs/diagrams/mermaid/69-stop-sequences-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Incoming tokens"] -->
    B["Retain possible prefix"] -->
    C["Match stop"] -->
    D["Emit safe prefix"]
```
</details>

## 2. 手算或故障案例

停止 [2,3]，chunk [1,2] 与 [3,4]，只输出 [1]。

## 3. 动手实验

collect(chunks,stop) 返回输出 token 与停止标记；惰性消费，匹配后不读取后续。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 69-stop-sequences --exercise
python scripts/check.py 69-stop-sequences
```

## 4. 消融与研究作业

用 Trie 或 Aho–Corasick 扩展至多个停止模式，测试重叠前缀及 chunk 边界。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/itertools.html
