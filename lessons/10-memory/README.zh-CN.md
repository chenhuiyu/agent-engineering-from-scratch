# 短期、长期记忆与 SQLite

<!-- landing-page -->

[English](README.md) · [课程主页](../../README.zh-CN.md)

**难度：** 核心课 · **建议时间：** 60–120 分钟 · **前置：** 前面的课，尤其是上一课的实验

**基础阅读：** [扩展笔记](../../docs/foundations/04-retrieval.md)

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一个跟回家的偏好讲起，区分工作记忆、会话记忆与持久记忆，完整走一遍设定、临时覆盖、永久修改与删除一个偏好的过程，搭一个带作用域的 SQLite 事实存储，再讲清为什么最新的事实不一定是对的——然后讲版本、删除、所有可能出错的地方、五个常见误解，最后是带完整解答的习题。([English textbook](TEXTBOOK.md))

**阅读建议：** 第一遍读第 1–4 节，然后做实验；第二遍读第 5–8 节，再跑研究实验、每次只改一个变量。

学完这一课，你能按作用域与来源存事实、并判断记忆系统是不是在提供已删除或超出作用域的事实——标准见下面的“验收”。

![短期、长期记忆与 SQLite](../../docs/diagrams/textbook/10-concept.zh-CN.svg)
*图：范围和删除是准入规则，不是排序分数。一个事实只有在范围内、未过期、未被删除时才会被检索到。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 Memory 类，支持 put(user, key, value)、get、delete、close；构造器接受 path，默认 ":memory:"；SQLite 以 (user, key) 为复合主键做 UPSERT，get 对不存在的事实返回 None。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 10-memory
# 再用验收测试检查你自己的实现
python scripts/check.py 10-memory --exercise
```

也可以直接用 `python -m unittest discover -s lessons/10-memory -p 'test_lab.py' -v` 跑测试。

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

再跑 [research.py](research.py) 里的研究实验：它在教材时间线的 5 个查询上对比“只取最新”策略与带作用域策略——前者答对 4 个，后者 5 个全对，唯一错的是临时覆盖漏进了新会话。

**进阶作业：** 加入版本、证据、时间有效性、冲突策略和遗忘测试；分析删除对索引、备份和摘要的影响。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/04-retrieval.md)
- **延伸学习：** [SQLite Python docs](https://docs.python.org/3/library/sqlite3.html) · [Generative Agents paper](https://arxiv.org/abs/2304.03442) · [Awesome LLM Memory](https://github.com/chenhuiyu/awesome-llm-memory)
