# Tool Calling 与工具契约

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

工具由名称、描述、输入 Schema、输出契约组成。模型仅提出调用，受信任的 runtime 校验和执行。使用注册表白名单，而不是 eval 或动态执行任意代码。读取与写入应有不同权限。

图：模型只提出调用，注册表与分发器决定实际执行什么，观察结果再反馈给模型。

```mermaid
graph LR
    A["Model"] --> B["Propose tool call"]
    B --> C["Registry lookup"]
    C -->|"unknown tool"| D["Return error"]
    C -->|"known tool"| E["Validate arguments"]
    E --> F["Dispatcher executes"]
    F --> G["Observation"]
    G --> A
```

## 2. 工程案例与运行机制

库存查询只接受 sku；未知工具、非法参数、找不到商品分别返回稳定错误码，避免暴露底层异常。

## 3. 动手实验

实现 dispatch(name,args,catalog)，支持 lookup_stock；args 仅包含非空字符串 sku；返回 ok/stock 或 ok/error，错误为 unknown_tool、invalid_args、not_found。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 05-tool-calling --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加入只读订单工具；为每个工具定义权限、超时、幂等语义、可重试错误与返回大小限制。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents)
- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
