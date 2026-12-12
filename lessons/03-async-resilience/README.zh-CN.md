<!-- landing-page -->
# 03. Async I/O、有界并发与故障恢复

[English](README.md) · [课程主页](../../README.zh-CN.md) · [上一课](../02-http-pagination/README.zh-CN.md) · [下一课](../04-llm-foundations/README.zh-CN.md)

> **读完整章节：** [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——本课的书式长篇版本，有故事引入、概念定义、手算实例、数学推导，以及带完整解答的练习题。本页只是着陆页。

**基础 · 90–120 分钟 · Python 3.11+**

## 开始之前

- Python 3.11 或更高版本，用 `python --version` 检查。
- 所有命令都在仓库根目录下运行，也就是包含 `scripts/check.py` 的那个目录。
- 本课不需要 API Key、付费模型或 GPU。

## 学完这一课，你会

- 用协程让 I/O 等待重叠，并分清并发和并行。
- 用信号量限制活跃的工作，并说出这个上限限制什么、不限制什么。
- 处理超时和取消，包括每次退出都必须运行的清理。
- 分清每次调用的超时和共享的 deadline。
- 认出一次超时的写操作影响未知——以及为什么永远不能盲目重试它。
- 判断什么时候信号量就够了，什么时候需要有界队列加固定 Worker。

## 做到以下几点，算学完

- [ ] 能追踪 `fetch_all` 在四个 100 毫秒调用、上限为 2 时的运行，并在运行之前预测出结果。
- [ ] 能说出调用超时时 `finally` 代码块保证了什么。
- [ ] 能解释为什么每次调用的超时不是 deadline。
- [ ] [exercise.py](exercise.py) 里的实现通过了实验测试。
- [ ] 自己加了一条原创的超时或取消测试，并看着它通过。

## 跑实验

跑参考实现的测试：

```bash
python scripts/check.py 03-async-resilience
```

用同一套测试跑你在 [exercise.py](exercise.py) 里的实现：

```bash
python scripts/check.py 03-async-resilience --exercise
```

两条命令都在仓库根目录下运行。开始之前第一条必须通过，实现做完之后第二条必须通过。

## 实验之后

- 读[进阶研读](DEEP_DIVE.zh-CN.md)，看本章的进阶扩展。
- 实验测试通过后，继续下一课。

## 文件

| 文件 | 说明 |
|---|---|
| [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) | 完整章节：故事引入、概念定义、手算实例、数学推导、带完整解答的练习题 |
| [exercise.py](exercise.py) | 在这里写你的实现——`fetch_all` |
| [solution.py](solution.py) | 测试对照的参考实现 |
| [test_lab.py](test_lab.py) | 实验测试：结果顺序、并发峰值、超时 |
| [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) | 进阶研读：利特尔法则、百万任务反例、分层实验 |

[下一课 → LLM、Token 与结构化输出](../04-llm-foundations/README.zh-CN.md)
