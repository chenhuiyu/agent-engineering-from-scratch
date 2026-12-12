# 首次可复现实验结果 · 2026-12-12

[English](RESULTS.md) · [评测协议](README.zh-CN.md)

**来源：** [GitHub Actions 实际运行记录](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397)；代码提交 [f10b4f7](https://github.com/chenhuiyu/agent-engineering-from-scratch/commit/f10b4f75009f3f1a3843c8e5c43b663046c487cc)。两个 job 成功，生成 scifact-results 与 component-results Artifact。以下为日志实际输出的四舍五入指标；逐查询结果、版本与区间见 Artifact（受保留期限限制）。

## 真实公开数据集：BEIR SciFact test

| Variant | nDCG@10 | Recall@10 | MRR@10 |
|---|---:|---:|---:|
| Overlap | 0.4830 | 0.5969 | 0.4569 |
| BM25 | 0.6617 | 0.7909 | 0.6276 |
| No length normalization | 0.6456 | 0.7596 | 0.6174 |
| No title | 0.6472 | 0.7715 | 0.6151 |

固定协议下，BM25 相比词重合 nDCG@10 增加约 0.1787；移除长度归一化或标题均降低点估计。未查看配对区间时不声称统计显著。此实验评价检索组件，不评价生成答案或完整 Agent，也不宣称等价官方实现排行榜分数。

## 合成组件实验（非 GPU 测量）

| Scheduler | Mean completion (ticks) | Makespan (ticks) |
|---|---:|---:|
| Static | 1376.375 | 2821 |
| Continuous | 770.375 | 1585 |

| KV block size | Reserved bytes | Unused fraction |
|---|---:|---:|
| 4 | 1,650,458,624 | 2.39% |
| 16 | 1,809,842,176 | 10.99% |
| 32 | 1,992,294,400 | 19.14% |
| 64 | 2,407,530,496 | 33.08% |

30 个种子的 Bernoulli Bandit：基线 0 与 .5 的最终动作 1 概率均值分别 0.994755、0.994864；样本标准差分别 0.0000200、0.0005640。小差异不能证明某基线普遍更优。调度是模拟 tick，KV 字节为模型几何估算，不是实测显存。

## 复现

```bash
python -m benchmarks.scifact --download
python -m benchmarks.components
```

保留完整 JSON 与 Git revision，变更配置需记录新运行，不覆盖历史结果。
