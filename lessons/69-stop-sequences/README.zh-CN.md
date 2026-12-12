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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

流 Stop Sequence 为可跨 token/网络块的分隔符。缓足后缀查未来匹配，仅发安全文本，按政策最早完整匹配停。与 EOS、max tokens、断连不同。

### 先预测，再看答案

**问题：** Stop="END"，块["abE","N","Dtail"]，用户看到？

<details><summary>完整参考解析</summary>

仅 ab；缓 E 再 EN 不发，完整 END 停且丢 tail。正常 EOF 无匹配 flush 安全后缀；异常断连按协议不完整态。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def collect(chunks,stop):
    stop=list(stop)
    if not stop:raise ValueError("empty stop")
    buf=[];out=[]
    for chunk in chunks:
        for t in chunk:
            buf.append(t)
            if buf==stop:return out,True
            while buf and buf!=stop[:len(buf)]:
                out.append(buf.pop(0))
    return out+buf,False
```

</details>

```bash
python scripts/check.py 69-stop-sequences
python scripts/check.py 69-stop-sequences --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

测每切分、多重叠 delimiter、UTF8 边界、空非法 Stop。全拼 Oracle 比增量，验无泄露缓冲有界。独立测取消/EOS；文字匹配非工具授权。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
