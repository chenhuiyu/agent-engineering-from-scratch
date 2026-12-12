<!-- landing-page -->
# 04. LLM、Token 与结构化输出

[English](README.md) · [课程主页](../../README.zh-CN.md) · [上一课](../03-async-resilience/README.zh-CN.md) · [下一课](../05-tool-calling/README.zh-CN.md)

> **读完整章节：** [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——本课的书式长篇版本，有故事引入、概念定义、手算实例、数学推导，以及带完整解答的练习题。本页只是着陆页。

**基础 · 120–150 分钟 · Python 3.11+**

## 开始之前

- Python 3.11 或更高版本，用 `python --version` 检查。
- 所有命令都在仓库根目录下运行，也就是包含 `scripts/check.py` 的那个目录。
- 本课不需要 API Key、付费模型或 GPU。

## 学完这一课，你会

- 把文字变成 token，并明白 token 数取决于分词器，不取决于字符数。
- 用 softmax 把 logit 变成概率，并说出温度改变了什么。
- 手算一个序列的概率，并说出它为什么随每个 token 下降。
- 给上下文窗口做预算，包括输出预留。
- 校验结构化的模型输出——并说出校验证明不了什么。
- 说出一个置信度数字能证明什么、不能证明什么。

## 做到以下几点，算学完

- [ ] 能手算 softmax，包括稳定性平移，并解释平移为什么什么都不改变。
- [ ] 能解释为什么一份合法的 JSON 答案证明不了一个订单状态，以及什么样的证据才能证明。
- [ ] 能解释为什么温度改变的是集中程度，不是正确性。
- [ ] [exercise.py](exercise.py) 里的实现通过了实验测试。
- [ ] 自己加了一条原创的边界测试，并看着它通过。

## 跑实验

跑参考实现的测试：

```bash
python scripts/check.py 04-llm-foundations
```

用同一套测试跑你在 [exercise.py](exercise.py) 里的实现：

```bash
python scripts/check.py 04-llm-foundations --exercise
```

两条命令都在仓库根目录下运行。开始之前第一条必须通过，实现做完之后第二条必须通过。

## 实验之后

- 读[进阶研读](DEEP_DIVE.zh-CN.md)，看本章的进阶扩展。
- 实验测试通过后，继续下一课。

## 文件

| 文件 | 说明 |
|---|---|
| [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) | 完整章节：故事引入、概念定义、手算实例、数学推导、带完整解答的练习题 |
| [exercise.py](exercise.py) | 在这里写你的实现——`parse_triage` |
| [solution.py](solution.py) | 测试对照的参考实现 |
| [test_lab.py](test_lab.py) | 实验测试：一次接受、四次拒绝 |
| [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) | 进阶研读：自回归、语义正确性、分层实验 |

[下一课 → 工具调用与工具契约](../05-tool-calling/README.zh-CN.md)
