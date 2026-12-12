# Multi-Agent 路由与交接

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

多 Agent 可以分离专业能力和上下文，但增加协调、延迟、权限边界与故障复杂度。交接需要明确状态契约、任务所有者和终止条件。

图：路由器把每个任务交给一位专家，交接携带明确状态，每个副作用只有一位负责人。

```mermaid
graph TD
    A["User request"] --> B["Router"]
    B --> C["Billing agent"]
    B --> D["Shipping agent"]
    B --> E["Support agent"]
    C --> F["Handoff with state"]
    D --> F
    E --> F
    F --> G["Single owner acts"]
```

## 2. 工程案例与运行机制

入口 Agent 交给 shipping 专家，专家返回答案；未知目标、重复交接与超限应失败。

## 3. 动手实验

实现 handoff(start,handlers,max_hops=4)，handler 返回 {answer:string} 或 {next:name}，非法状态或循环抛 RuntimeError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 12-multi-agent --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

允许带进度的重复访问；加入 typed handoff、共享状态权限、并行分支与冲突合并。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [OpenAI agent orchestration](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
- [Agents SDK](https://openai.github.io/openai-agents-python/agents/)
