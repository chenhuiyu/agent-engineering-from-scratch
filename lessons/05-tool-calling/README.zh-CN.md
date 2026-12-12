# Tool Calling 与工具契约

<!-- landing-page -->

[English](README.md) · [课程主页](../../README.zh-CN.md)

**难度：** 核心课 · **建议时间：** 60–120 分钟 · **前置：** 前面的课，尤其是上一课的实验

**基础阅读：** [扩展笔记](../../docs/foundations/03-llm.md)

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一个需要查、而不是猜的问题讲起，为一次库存查询搭起最小的类型化契约，一步一步走通分发器，盘点所有可能出错的地方，再把形状校验和权限分开讲清——然后讲为什么读不是写、注册表如何扩大而不丢边界、五个常见误解，最后是带完整解答的练习题。([English textbook](TEXTBOOK.md))

学完这一课，你能讲清为什么工具提议不是许可、自己实现一个类型化分发器、并判断它离生产还缺什么——标准见下面的“验收”。

![Tool Calling 与工具契约](../../docs/diagrams/localized/05-tool-calling.zh-CN.svg)
*图：模型只提出调用，注册表与分发器决定实际执行什么，观察结果再反馈给模型。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `dispatch(name, args, catalog)`，支持 `lookup_stock` 工具。只接受恰好含一个键 `sku` 的字典 `args`，且 `sku` 必须为非空字符串。成功返回 `{"ok": True, "stock": n}`——零库存是有效成功，不是商品不存在；失败返回 `{"ok": False, "error": 原因}`，未注册的工具名用 `unknown_tool`，参数不合法用 `invalid_args`，记录不存在用 `not_found`。[test_lab.py](test_lab.py) 的验收测试把契约定死：

```python
dispatch("lookup_stock", {"sku": "A"}, {"A": 0}) == {"ok": True, "stock": 0}
dispatch("delete", {}, {})["error"] == "unknown_tool"
dispatch("lookup_stock", {"sku": 1}, {})["error"] == "invalid_args"
dispatch("lookup_stock", {"sku": "X"}, {})["error"] == "not_found"
```

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 05-tool-calling
# 再用验收测试检查你自己的实现
python scripts/check.py 05-tool-calling --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。[research.py](research.py) 用同一批允许与禁止的样例，对比了只做模式检查的分发与带范围授权的分发：只做模式检查会放过 1 次越权读取，带范围授权放过 0 次。

**进阶作业：** 加入只读订单工具；为每个工具定义权限、超时、幂等语义、可重试错误与返回大小限制；证明即使模型要求，未注册的变更操作也不可能执行。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/03-llm.md)
- **延伸学习：** [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents) · [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
