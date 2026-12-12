# Context Engineering 与预算分配

<!-- landing-page -->

[English](README.md) · [课程主页](../../README.zh-CN.md)

**难度：** 核心课 · **建议时间：** 60–120 分钟 · **前置：** 前面的课，尤其是上一课的实验

**基础阅读：** [扩展笔记](../../docs/foundations/04-retrieval.md)

## 读完整教材

先读这里：**[完整教材（中文）：上下文窗口——把有限空间分给有用信息](TEXTBOOK.zh-CN.md)**——书式长篇：把上下文窗口变成一个打包问题——必选内容先入选，可选内容按价值排序，预留输出空间；接着讲清为什么优先级贪心不是最优、背包问题与动态规划解法如何工作、实践中贪心多久输一次，以及背包模型本身错在哪里（依赖关系、边际递减、版本与权限），最后是带完整解答的习题。([English textbook](TEXTBOOK.md))

**阅读建议：** 第一遍读第 1–4 节，然后做实验；第二遍读第 5–8 节，再跑研究实验、每次只改一个变量。

学完这一课，你能给上下文窗口做预算、自己实现一个打包器、并判断贪心打包什么时候够用——标准见下面的“验收”。

![Context Engineering 与预算分配](../../docs/diagrams/localized/08-context-engineering.zh-CN.svg)
*图：上下文预算是固定的——必选内容先入选，可选内容竞争剩余空间，并预留输出空间。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `pack(required, optional, budget, cost)`。契约如下：

- `required` 是必须保留的字符串列表；`optional` 是 `(priority, text)` 对的列表；`cost` 是注入的成本函数，例如 `len`。
- 返回字符串列表：先放全部必选项，再按优先级降序加入可选项（并列保持输入顺序），装不下的跳过。
- 必选项本身超出预算时，抛 `ValueError`。
- 例子：`pack(["sys"], [(1, "aa"), (3, "longgg"), (2, "bb")], 7, len)` 返回 `["sys", "bb", "aa"]`。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

本实验假设成本非负；生产实现应显式校验这一前提。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 08-context-engineering
# 再用验收测试检查你自己的实现
python scripts/check.py 08-context-engineering --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

也可以直接用 `python -m unittest discover -s lessons/08-context-engineering -p 'test_lab.py' -v` 跑测试。

也可以跑 [research.py](research.py) 里的贪心与精确解对比实验（见 [research.ipynb](research.ipynb)），测一测贪心打包多久输给最优解一次。

**进阶作业：** 对比优先级贪心与 0/1 背包；加入相关性、多样性、信息时效与输出保留。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/04-retrieval.md)
- **延伸学习：** [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) · [Tokenization overview](https://platform.openai.com/tokenizer)
