# Benchmark 与消融实验

[English](README.md) · [课程首页](../README.zh-CN.md)

[首次实际运行结果](RESULTS.zh-CN.md) · [GitHub Actions](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397)

## A. 真实公开数据集：BEIR SciFact

使用官方 SciFact test qrels（约 300 查询、5K 科学文档）。下载地址、MD5 来自 [BEIR 官方说明](https://github.com/beir-cellar/beir/wiki/Datasets-available)，运行结果记录 SHA-256 与 Git revision。不把数据集打包进 MIT 仓库。

| 变体 | 固定因素 | 改变因素 |
|---|---|---|
| overlap | 相同语料、分词、query、qrels、top-10 | 词重合计数 |
| bm25 | 同上 | BM25 k1=1.2,b=.75，标题+摘要 |
| no_length_norm | BM25 其余参数相同 | b=0 |
| no_title | BM25 其余参数相同 | 去掉标题字段 |

指标：nDCG@10（线性 graded gain）、Recall@10、MRR@10、排序耗时、按查询配对 bootstrap 95% 区间。固定 Unicode 词分割、大小写归一，不做 stemming；这是独立教学实现，不宣称复现官方 Pyserini 分数。查询仅来自 test qrels，不用测试集选参数。每个查询的排序与分数保存在结果 JSON。

```bash
python -m unittest benchmarks.test_scifact -v
python -m benchmarks.scifact --download
```

结果：`benchmarks/results/scifact.json`。GitHub Actions 的 Reproducible benchmarks 工作流上传结果 Artifact。未成功运行时不得填入分数，网络下载失败需报告。

## B. 组件消融：合成而非真实模型评测

```bash
python -m benchmarks.components
```

固定种子 42 的请求长度轨迹，比较静态/连续批处理完成 tick 与 KV 分页碎片；30 个种子的 REINFORCE Bandit 对比基线；Beam Search 宽度 1/2。结果记录每请求/每种子数据、均值及方差；模拟 tick 不是实际 GPU 延迟。

## C. 后续公开 Agent Benchmark 协议

- [SWE-bench](https://github.com/SWE-bench/SWE-bench)：使用官方容器和固定 Verified 实例 ID；报告 resolved rate、实际 token 与失败类型。
- [AgentBench](https://github.com/THUDM/AgentBench)：固定官方 dev/test 环境、最大动作数和模型版本。
- [AgentDojo](https://github.com/ethz-spylab/agentdojo)：分别报告正常效用和未授权副作用。

以上三个为待运行方案，不是当前实现。真实模型评测需要模型配置、预算及隔离执行环境；不自动调用付费 API。
