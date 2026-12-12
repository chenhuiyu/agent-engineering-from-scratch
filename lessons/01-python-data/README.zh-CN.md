<!-- landing-page -->
# 01. Python 数据与消息契约

[English](README.md) · [课程主页](../../README.zh-CN.md) · [下一课：HTTP 分页](../02-http-pagination/README.zh-CN.md)

> **读完整章节：** [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——本课的书式长篇版本，有故事引入、概念定义、手算实例、数学推导，以及带完整解答的练习题。本页只是着陆页。

**基础 · 不需要 Agent 经验 · 60–90 分钟 · Python 3.11+**

## 开始之前

- Python 3.11 或更高版本，用 `python --version` 检查。
- 所有命令都在仓库根目录下运行，也就是包含 `scripts/check.py` 的那个目录。
- 本课不需要 API Key、付费模型或 GPU。

## 学完这一课，你会

- 把一条聊天消息当作数据契约：一个恰好有 `role` 和 `content` 两个字段的字典。
- 分清 JSON 语法、消息形状和取值合法性——三道关，每道关有自己的失败。
- 明白复制列表为什么还会共享里面的内容，以及什么时候该用新建记录或深拷贝来修。
- 明白调用方为什么不能靠在一个字段里写下 `system` 这个词就给自己授予系统角色。
- 一遍扫描数出历史里每种角色的数量，并说出时间和空间代价。
- 写一条拒绝测试，点名它拒绝的那份输入。

## 做到以下几点，算学完

- [ ] 能说出三道关——解码、形状、取值——以及每一道关产生的错误。
- [ ] 能预测改动历史的浅复制会发生什么，并说出怎么防止。
- [ ] 能解释为什么来自外部文字的 `system` 角色是一份主张，不是一个身份。
- [ ] [exercise.py](exercise.py) 里的实现通过了实验测试。
- [ ] 自己加了一条原创的拒绝测试，并看着它通过。

## 跑实验

跑参考实现的测试：

```bash
python scripts/check.py 01-python-data
```

用同一套测试跑你在 [exercise.py](exercise.py) 里的实现：

```bash
python scripts/check.py 01-python-data --exercise
```

两条命令都在仓库根目录下运行。开始之前第一条必须通过，实现做完之后第二条必须通过。

## 实验之后

- 读[进阶研读](DEEP_DIVE.zh-CN.md)，看本章的进阶扩展。
- 实验测试通过后，继续下一课。

## 文件

| 文件 | 说明 |
|---|---|
| [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) | 完整章节：故事引入、概念定义、手算实例、数学推导、带完整解答的练习题 |
| [exercise.py](exercise.py) | 在这里写你的实现——`parse_message` |
| [solution.py](solution.py) | 测试对照的参考实现 |
| [test_lab.py](test_lab.py) | 实验测试：一次接受、五次拒绝 |
| [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) | 进阶研读：身份、序列化与重复键实验 |

[下一课 → HTTP 与游标分页](../02-http-pagination/README.zh-CN.md)
