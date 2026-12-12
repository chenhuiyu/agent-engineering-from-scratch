# Context Engineering 与预算分配

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

上下文是有限资源，不是无限记忆。将系统策略、当前任务与关键状态设为必选；检索文档、历史摘要等按优先级加入。预留输出预算并计算工具 schema 的开销。

图：上下文预算是固定的——必选内容先入选，可选内容竞争剩余空间，并预留输出空间。

```mermaid
graph TD
    A["Total budget"] --> B["Mandatory items first"]
    B --> C["Optional items by value"]
    C --> D["Fits in budget?"]
    D -->|"yes"| E["Include"]
    D -->|"no"| F["Drop or summarize"]
    E --> G["Reserve output space"]
    F --> G
    G --> H["Assemble prompt"]
```

## 2. 工程案例与运行机制

预算 10，必选成本 4，剩余 6；优先放入有价值的文档，不能裁掉权限策略。

## 3. 动手实验

实现 pack(required,optional,budget,cost)，optional 是 (priority,text)，按优先级降序贪心加入，必选超预算抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 08-context-engineering --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

对比优先级贪心与 0/1 背包；加入相关性、多样性、信息时效与输出保留。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
- [Tokenization overview](https://platform.openai.com/tokenizer)
