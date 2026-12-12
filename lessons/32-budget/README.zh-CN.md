# 成本预算与预留

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

Agent 成本跨模型调用、重试和工具累积。执行前预留最坏成本，结束按真实用量结算。金额采用整数最小单位或 Decimal。预算不等于供应商账单保证，未知费用需对账。

图：任务执行中持续跟踪花费对照上限——接近上限降级，到达上限停止。

```mermaid
graph TD
    A["Start task"] --> B["Track spend"]
    B --> C["Near cap?"]
    C -->|"yes"| D["Degrade quality"]
    C -->|"no"| E["Continue"]
    B --> F["Cap reached?"]
    F -->|"yes"| G["Stop task"]
    F -->|"no"| E
    E --> B
```

## 2. 工程案例

预算 100：预留 60，拒绝另一笔 60，第一笔实际 30，释放 30。

## 3. 动手实验与契约

实现 Budget(limit)、reserve(key,max_cost)、settle(key,actual)；拒绝重复 key、非法费用、超预留结算；保留完成 key。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 32-budget --exercise
```

## 4. 进阶研究作业

加入原子分布式预留与超时计费不确定状态，比较任务与用户预算。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/cookbook/topic/agents
