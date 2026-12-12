<!-- landing-page -->
# SQL 事务与原子状态更新

[English](README.md) · [上一课](../38-backpressure/) · [课程首页](../../README.zh-CN.md) · [下一课](../40-deterministic-replay/)

**级别：** L0 · **建议时间：** 90–150 分钟 · **前置：** 第 01 课，尤其是 Python 数据类型与函数调用

## 阅读完整章节

从这里开始：**[教材：SQL 事务——要么一次提交，要么什么都不改](TEXTBOOK.zh-CN.md)**——完整的书式章节。从一个可能收一半钱的预算钱包讲起，定义本章立足的五个概念（事务、原子性、隔离性、幂等键、条件更新），逐行写出一个带保护的扣款函数，实测它所防止的丢失更新，证明它所保持的会计不变量，最后是练习与完整解答。（[English textbook](TEXTBOOK.md)）

学完本课，你能写出一个绝不会半途而废的扣款函数，能解释为什么先读再写是竞态，并准确说清事务保证什么、不保证什么——见下面的“完成标准”。

第一遍：读第 1–4 节，然后做实验；第二遍：读第 5–9 节，再做深入阅读里的进阶作业——第 7、8 节的数学是第 4 节代码长成这样的原因。

![debit() 在一个事务内：提交或回滚](../../docs/diagrams/mermaid/39-sql-transactions-1.svg)
*图：BEGIN IMMEDIATE、读余额、条件 UPDATE、一次提交或回滚——没有中间状态。*

## 章节地图

1. 一个需要事务的问题
2. 五个词就够用了
3. 一次完整的运行，一步一步看
4. 写出扣款函数
5. 所有可能出错的地方
6. 难题：为什么不能先读再写？
7. 从代码到状态机
8. 不变量的数学
9. 这样做安全的代价
10. 三种转钱的办法
11. 五个误解
12. 带完整解答的练习
13. 小结与下一步

## 动手实验

在 [exercise.py](exercise.py) 里实现 `debit(db, op, amount)`，在空闲的 SQLite 连接上使用单个事务。成功或重放同一操作返回 `True`，余额不足返回 `False`。拒绝非正数金额和冲突的操作 ID 复用，失败时回滚。先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现契约，不要照抄参考实现。仅用 Python 标准库。

```bash
# 从仓库根目录运行——参考检查
python scripts/check.py 39-sql-transactions
# 用验收测试检查你的实现
python scripts/check.py 39-sql-transactions --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支为什么存在。

**进阶：** 用两个独立连接访问临时数据库，在 UPDATE 之后注入故障，证明不存在部分扣款。比较乐观并发控制与 `BEGIN IMMEDIATE`，包括锁超时。

## 完成标准

- [ ] 我能说清事务保证什么、不保证什么。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界情况，并尝试了进阶作业。
- [ ] 我能说清离生产部署还缺什么。

## 链接

- **教材：** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py)
- **更多：** [深入阅读](DEEP_DIVE.zh-CN.md)
- **延伸阅读：** [Python sqlite3 文档](https://docs.python.org/3/library/sqlite3.html)
