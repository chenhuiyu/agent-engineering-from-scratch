<!-- landing-page -->
# Worker 租约与 Fencing Token

[English](README.md) · [上一课](../40-deterministic-replay/) · [课程首页](../../README.zh-CN.md) · [下一课](../42-authority-boundaries/)

**级别：** L4 · **建议时间：** 90–150 分钟 · **前置：** 第 40 课，尤其是确定性重放与事件顺序

## 阅读完整章节

从这里开始：**[教材：Fencing Token——租约是许可，令牌才是证明](TEXTBOOK.zh-CN.md)**——完整的书式章节。从一个睡过自己租约过期时间、覆盖了更新结果的工作者讲起，定义本章立足的五个概念（租约、fencing token、单调时钟、接收端、陈旧写入），逐行写出一个租约协调者和一个接收端，度量 fencing 看不见的窗口，证明它确实提供的安全性质，最后是练习与完整解答。（[English textbook](TEXTBOOK.md)）

学完本课，你能在资源那里拦住陈旧工作者，能解释为什么检查必须活在接收端，并准确说清 fencing 保证什么、不保证什么——见下面的“完成标准”。

第一遍：读第 1–4 节，然后做实验；第二遍：读第 5–9 节，再做深入阅读里的进阶作业——第 7、8 节的数学是第 4 节代码长成这样的原因。

![租约、令牌、接收端：fencing 如何拦住陈旧写入](../../docs/diagrams/mermaid/41-fencing-tokens-1.svg)
*图：每份租约拿到更高的令牌；接收端只接受不小于它见过的最大值的令牌。*

## 章节地图

1. 一个需要围栏的问题
2. 五个词就够用了
3. 一次完整的运行，一步一步看
4. 写出租约和接收端
5. 所有可能出错的地方
6. 难题：Fencing 看不见什么？
7. 从代码到状态机
8. 令牌顺序的数学
9. Fencing 的代价
10. 三种拦住陈旧工作者的办法
11. 五个误解
12. 带完整解答的练习
13. 小结与下一步

## 动手实验

在 [exercise.py](exercise.py) 里实现 `Lease.acquire(now, ttl)` 和 `Sink.write(token, value)`。`acquire` 返回递增的整数令牌，租约有效时返回 `None`；`write` 只接受不小于之前接受过的最大值的正令牌。两者都是单线程模拟。先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现契约，不要照抄参考实现。仅用 Python 标准库。

```bash
# 从仓库根目录运行——参考检查
python scripts/check.py 41-fencing-tokens
# 用验收测试检查你的实现
python scripts/check.py 41-fencing-tokens --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支为什么存在。

**进阶：** 做一份带时钟跳变和工作者暂停的故障时间表。把协调者换成事务型计数器，让接收端更新原子化。

## 完成标准

- [ ] 我能说清 fencing 保证什么、不保证什么。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界情况，并尝试了进阶作业。
- [ ] 我能说清离生产部署还缺什么。

## 链接

- **教材：** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py)
- **更多：** [深入阅读](DEEP_DIVE.zh-CN.md)
- **延伸阅读：** [Redis 分布式锁](https://redis.io/docs/latest/reference/patterns/distributed-locks/)
