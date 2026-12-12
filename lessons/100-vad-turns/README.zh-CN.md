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
