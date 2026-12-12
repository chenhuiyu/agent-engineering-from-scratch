# 02. HTTP、REST API 与游标分页

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb)

[English](README.md) · [上一课](../01-python-data/README.zh-CN.md) · [课程主页](../../README.zh-CN.md) · [下一课](../03-async-resilience/README.zh-CN.md)

**基础篇 · 建议 90–120 分钟 · 前置：[第 1 课（Python 数据）](../01-python-data/README.zh-CN.md) · Python 3.11+**

**基础阅读：** [扩展笔记](../../docs/foundations/02-http.md)

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一张不会静止的清单讲起，用六个词撑起整章，完整跑一遍、一步一步看，再把收集器搭起来；然后是所有可能出错的地方、三种策略同一组数据的实验、移位位置的算术，以及快照的代价。结尾是五个误解，以及带完整解答的 Q1–Q5 习题。([English textbook](TEXTBOOK.md))

学完这一课，你能从分页 API 读全结果、可靠终止，并避免一次超时就重复执行操作——标准见下面的“验收”。

![游标分页](../../docs/diagrams/textbook/02-concept.zh-CN.svg)
*图：游标是服务端续读契约，不是页码。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `collect(fetch, max_pages=100)`。教学版 `fetch(cursor)` 返回 `(items, next_cursor)`；fetch 由参数传入，所以实验不发真实 HTTP 请求，可离线运行。只有 `next_cursor` 为 None 才是正常结束：空页可能继续，重复游标抛 `RuntimeError("cursor cycle")`，页数预算耗尽抛 `RuntimeError("page limit")`。先读 [test_lab.py](test_lab.py)，独立实现契约，再对照 [solution.py](solution.py)。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 02-http-pagination
# 再用验收测试检查你自己的实现
python scripts/check.py 02-http-pagination --exercise
```

也可以点顶部的 **Open in Colab** 徽章，直接在浏览器里运行交互式笔记本，无需配置。

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

**进阶作业：** 实现稳定 ID 去重（保持第一次出现的顺序），以及一个有界退避函数（没有足够时间等完整延迟时返回 None）。再跑 [research.py](research.py) 里的实验：在同一组数据上比较 Offset、Keyset、Snapshot 三种策略在并发插入与删除下的表现，记录重复数、遗漏数、调用数与终止原因。

## 验收

- [ ] 我能解释 HTTP 请求与响应及常见状态码。
- [ ] 我能手算 Offset 和 Keyset 的并发插入反例。
- [ ] 我能说明空页、游标环与页数预算的不同终态。
- [ ] 我能区分读超时与可能产生副作用的写超时。
- [ ] 我已完成练习并添加至少一个边界测试。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [核心笔记本](notebook.ipynb) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/02-http.md)
- **延伸学习：** [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) · [GitHub API 分页](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api) · [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
