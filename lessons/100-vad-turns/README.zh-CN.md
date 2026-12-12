# 语音 Agent 轮次切分与滞回

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../99-temporal-alignment/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

语音 Agent 不应在一个安静帧后立即结束轮次。简单滞回 VAD 在连续 N 活跃帧后开始，连续 M 安静帧后结束。输出半开区间，保留已确认语音段的首活跃帧。输入已分类语音/非语音，并非原始音频；真实系统处理打断、ASR 不确定性与端点延迟。

![Voice agent turn segmentation with hysteresis](../../docs/diagrams/mermaid/100-vad-turns-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Frame speech flags"] -->
    B["Onset threshold"] -->
    C["Offset hysteresis"] -->
    D["Speech intervals"]
```
</details>

## 2. 手算或故障案例

帧 [0,1,1,0,1,0,0]，onset=2、offset=2，输出 [1,5)。

## 3. 动手实验

segments 返回半开语音帧区间，排除确认尾部静音，未结束活跃段刷新至最后活跃帧。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 100-vad-turns --exercise
python scripts/check.py 100-vad-turns
```

## 4. 消融与研究作业

模拟停顿、背景噪声及打断，扫描阈值报告误切、漏轮次及端点延迟。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://github.com/snakers4/silero-vad

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

VAD 估声学语音存在；滞回 N 活跃启、M 静音终，抑短噪和停顿。非语义轮结束；端点延迟、Pre-roll、回声、打断需显式流态。

### 先预测，再看答案

**问题：** 20ms帧、start3、end10，确认延迟？120ms 停能结束？

<details><summary>完整参考解析</summary>

相对首活跃时间戳启动约40ms（三帧音频60ms），端点200ms静音。120ms仅6帧不够；长停仍可语义续，ASR/对话策略补。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def segments(frames,onset,offset):
    if type(onset) is not int or type(offset) is not int or onset<1 or offset<1:raise ValueError("invalid thresholds")
    out=[];start=None;active=quiet=0;last=-1
    for i,flag in enumerate(frames):
        if flag not in (0,1):raise ValueError("invalid flag")
        if flag:
            active+=1;quiet=0;last=i
            if start is None and active>=onset:start=i-onset+1
        else:
            active=0
            if start is not None:
                quiet+=1
                if quiet>=offset:
                    out.append((start,last+1));start=None;quiet=0
    if start is not None:out.append((start,last+1))
    return out
```

</details>

```bash
python scripts/check.py 100-vad-turns
python scripts/check.py 100-vad-turns --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模拟真语音标志/误报漏检/停顿/播报重叠，扫阈报假启拆合漏轮端点延迟。打断状态取消并保音频；真声学 VAD/ASR 独立录音评估。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
