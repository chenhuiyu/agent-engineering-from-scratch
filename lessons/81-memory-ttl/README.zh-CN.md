<!-- landing-page -->
# 记忆 TTL：一条事实能保真多久

[English](README.md) · [课程首页](../../README.zh-CN.md)

**读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材章节是本课的完整讲授：故事、定义、手算例子、失败模式、数学和带完整解答的练习 Q1–Q5。本页只是着陆页，所有教学内容都在教材里。先读教材章节，再用本页跑实验。

**级别：** L3 · **建议用时：** 含练习 90–180 分钟 · **前置知识：** 第 25 课（记忆版本化），尤其是显式冲突

## 学完你会

- 知道 TTL、截止时间、有效区间、逻辑过期、单调时钟是什么意思，以及它们如何配合。
- 明白在 10 写入、TTL 5 的事实为什么在 14.999 有效、在 15 过期。
- 懂得半开区间如何把边界放在过期那一边。
- 明白倒退的时钟步骤为什么在任何东西改变之前就被拒绝。
- 明白覆盖为什么同时替换值和截止时间。
- 懂得 TTL 如何以每个变化窗口精确的比率用未命中换新鲜度。
- 明白比变化间隔长的 TTL 为什么只有写入者可靠时才有效。
- 知道逻辑过期没有做什么：它从不移除存着的字节。
- 懂得死行的代价如何增长，以及为什么 TTL 需要一个清扫器。
- 会比较无 TTL、固定 TTL、按类型 TTL 与失效，知道什么时候加哪一个。

## 完成标准

- [ ] 我能说清关键思想和它们的 trade-off。
- [ ] 我能手算边界和覆盖。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `Memory`：单调时钟守卫、TTL 验证、截止时间存储、用 `>=` 判断过期。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 81-memory-ttl

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 81-memory-ttl --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：用中途停掉的写入者重放第 6 节的实验；加一个清扫器，报告有效行、死行和过期读取。参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
